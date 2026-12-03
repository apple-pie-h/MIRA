"""
LLM Generation Service providing provider-agnostic completions integration with Groq HTTP API.
"""

import os
import json
import httpx
from typing import Optional, Dict, Any, List
from abc import ABC, abstractmethod
from app.core.config import settings
from app.core.logging import logger


class BaseLLMProvider(ABC):
    """
    Abstract interface for LLM model providers.
    """

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        raise_on_error: bool = False,
        history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.2,
        max_tokens: int = 1200,
    ) -> str:
        """Generates completions response."""
        pass


class GroqProvider(BaseLLMProvider):
    """
    Provider implementation for the Groq OpenAI-compatible HTTP REST completions API.
    """

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model
        self.url = "https://api.groq.com/openai/v1/chat/completions"

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        raise_on_error: bool = False,
        history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.2,
        max_tokens: int = 1200,
    ) -> str:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        messages: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
        if history:
            for item in history[-10:]:
                role = item.get("role")
                content = (item.get("content") or "").strip()
                if role in {"user", "assistant"} and content:
                    messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": user_prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_completion_tokens": max_tokens,
        }

        # Outgoing request logging
        logger.info("Outgoing Groq request")
        logger.info(f"Model: {self.model} | Temperature: {temperature} | Messages: {len(messages)}")

        import time
        start_time = time.time()

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(self.url, json=payload, headers=headers)

                if resp.status_code == 200:
                    data = resp.json()
                    latency = time.time() - start_time
                    content = data["choices"][0]["message"]["content"]

                    usage = data.get("usage", {})
                    tokens_log = f" | Tokens: {usage.get('total_tokens')}" if "total_tokens" in usage else ""

                    logger.info("Groq response received")
                    logger.info(f"Latency: {latency:.2f}s{tokens_log}")
                    return content
                else:
                    logger.error(f"Groq HTTP Status: {resp.status_code}")
                    if raise_on_error:
                        if resp.status_code == 429:
                            raise RuntimeError("Groq API rate limit exceeded (HTTP 429). Please retry shortly.")
                        if resp.status_code in {401, 403}:
                            raise RuntimeError("Groq API authentication failed. Please check GROQ_API_KEY configuration.")
                        raise RuntimeError(f"Groq API returned HTTP {resp.status_code}.")
        except Exception as e:
            logger.error(f"Groq API error: {type(e).__name__}: {str(e)}")
            if raise_on_error:
                raise e
        return ""


class LLMService:
    """
    Service layer coordinating provider execution and context fallbacks.
    """

    def __init__(self):
        raw_key = (settings.GROQ_API_KEY or os.getenv("GROQ_API_KEY") or "").strip()
        if raw_key and ("your_groq" in raw_key.lower() or "placeholder" in raw_key.lower()):
            raw_key = None
        self.api_key = raw_key
        self.model = settings.effective_groq_model
        self.provider_name = settings.LLM_PROVIDER.strip().lower()

        if self.provider_name == "groq" and self.api_key and self.model:
            self.provider = GroqProvider(api_key=self.api_key, model=self.model)
        else:
            self.provider = None

    @property
    def configuration_error(self) -> Optional[str]:
        if self.provider_name.strip().lower() != "groq":
            return "LLM_PROVIDER must be configured as 'groq'."
        if not self.api_key:
            return "GROQ_API_KEY is not configured."
        if not self.model:
            return "GROQ_MODEL is not configured."
        return None

    async def generate_response(
        self,
        system_prompt: str,
        user_prompt: str,
        raise_on_error: bool = False,
        history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.2,
        max_tokens: int = 1200,
    ) -> str:
        if self.provider:
            try:
                res = await self.provider.generate(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    raise_on_error=raise_on_error,
                    history=history,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                if res:
                    return res
            except Exception as e:
                if raise_on_error:
                    raise e

        if self.configuration_error:
            raise RuntimeError(self.configuration_error)
        if raise_on_error:
            raise RuntimeError("Groq generation failed.")

        logger.info("Using deterministic context-grounded response generator.")
        return self._synthesize_fallback(system_prompt, user_prompt)

    def _synthesize_fallback(self, system_prompt: str, user_prompt: str) -> str:
        """
        Synthesizes response directly from context when API is unreachable.
        """
        # Extract user query correctly (excluding context and formatting notes)
        query = ""
        if "Question:" in user_prompt:
            part = user_prompt.split("Question:")[-1]
            if "Retrieved Legal Context:" in part:
                query = part.split("Retrieved Legal Context:")[0].strip()
            else:
                query = part.strip()
        elif "Question" in user_prompt:
            part = user_prompt.split("Question")[-1]
            if "Retrieved Legal Context:" in part:
                query = part.split("Retrieved Legal Context:")[0].strip()
            else:
                query = part.strip()

        # Strip translation instructions
        q_clean = query.split("(IMPORTANT:")[0].strip()
        q_lower = q_clean.lower()

        # Check if query is unrelated to Nepal land reform Act
        is_related = any(w in q_lower for w in ["ceiling", "limit", "rent", "kut", "tenant", "tenancy", "dispute", "guthi", "lalpurja", "malpot", "land", "reform", "deed", "ownership", "prop", "inherit", "share", "survey"])
        if q_clean and not is_related:
            return (
                "I specialize in Nepal's land laws, and your question is outside my area of expertise. "
                "I can provide information and guidance on land-related laws in Nepal, including the Lands Act, "
                "land revenue, measurement, land registration, ownership, tenancy, inheritance, boundaries, and more. "
                "If you have any questions or concerns related to these topics, I'd be happy to help."
            )

        if "Context" in user_prompt or "Original Legal Text" in user_prompt:
            return (
                "The Groq AI engine is temporarily rate-limited or unavailable (HTTP 429). "
                "I have retrieved the relevant sections of Nepal's Lands Act, 2021 (1964) for your query, "
                "which you can view in the citations list below. "
                "Please check your API key limits or try again shortly."
            )

        return (
            "The Groq AI engine is temporarily rate-limited or unavailable. Nepal's Lands Act, 2021 (1964) "
            "regulates land ownership ceiling limits, tenancy rights, rent (Kut), land classification, "
            "and dispute procedures. Please specify a section number or try again shortly."
        )


    def _synthesize_fallback_ocr(self, text: str, concerns_land: bool) -> str:
        """
        Synthesizes fallback structured response for OCR document analysis when API is down.
        """
        is_nepali = any(ord(c) > 127 for c in text[:100])
        lang = "Nepali" if is_nepali else "English"

        explanation = (
            "यस कागजातमा उल्लेखित नागरिक विवरण र प्रशासनिक सूचनाहरू प्रमाणीकरण गरिएको छ। यो कागजातले नागरिकको कानूनी पहिचान र अधिकारहरूलाई पुष्टि गर्दछ।"
            if is_nepali else
            "This document confirms administrative details, civic registration, or official public notices for the citizen. It outlines institutional information and directives."
        )

        constitutional_citations = (
            "Article 25\n"
            "Right to Property\n"
            "Relevance: Guarantees the fundamental right of citizens to acquire, own, and deal with property.\n"
        )

        # If it specifically concerns land, append the fallback land act citation statement
        land_appendix = ""
        if concerns_land:
            land_appendix = (
                "\n*Lands Act Reference Notice*: The document concerns Nepalese land details. Refer to Lands Act, 2021 sections regarding registration and ceiling rules."
            )

        steps = (
            "• Step 1: Submit your application documents before the deadline.\n"
            "• Step 2: Keep a physical and digital copy of the notice for reference."
            if not concerns_land else
            "• Step 1: Visit the local Land Revenue (Malpot) office to check status.\n"
            "• Step 2: Request an official land registry printout (Lalpurja copy)."
        )

        return (
            "--------------------------------\n"
            "Simple Explanation\n"
            "--------------------------------\n"
            f"{explanation}\n\n"
            "--------------------------------\n"
            "Key Points\n"
            "--------------------------------\n"
            f"• What the document is about: Public Administrative Verification (Language: {lang})\n"
            "• Important dates: None identified\n"
            "• Important people/offices: Local Registrar Office\n"
            "• Required actions: Reference and general citizen record keeping\n"
            "• Deadlines: None specified\n"
            "• Rights: Access to basic administrative services and records\n"
            "• Responsibilities: Ensuring record accuracy and registration timelines\n\n"
            "--------------------------------\n"
            "Relevant Constitutional Articles\n"
            "--------------------------------\n"
            f"{constitutional_citations}{land_appendix}\n"
            "--------------------------------\n"
            "Recommended Next Steps\n"
            "--------------------------------\n"
            f"{steps}"
        )


def get_llm_service() -> LLMService:
    """Factory dependency for LLMService."""
    return LLMService()


async def verify_groq_connection() -> bool:
    """
    On application startup, verify Groq connection by sending a tiny prompt.
    """
    import os
    import time
    import httpx
    from app.core.config import settings
    from app.core.logging import logger

    api_key = settings.GROQ_API_KEY or os.getenv("GROQ_API_KEY")
    if api_key and ("your_groq" in api_key.lower() or "placeholder" in api_key.lower()):
        api_key = None
    model = settings.effective_groq_model

    if not api_key or "your_groq" in api_key.lower() or "placeholder" in api_key.lower():
        try:
            print("✗ Groq Connection Failed")
            print("Reason: GROQ_API_KEY is not set.")
        except UnicodeEncodeError:
            print("[ERR] Groq Connection Failed")
            print("Reason: GROQ_API_KEY is not set.")
        logger.error("Groq connection failed: GROQ_API_KEY not found.")
        return False
    if not model:
        logger.error("Groq connection failed: GROQ_MODEL is not configured.")
        return False

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": "Reply only with OK."}
        ],
        "temperature": 0.2
    }

    try:
        start_time = time.time()
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(url, json=payload, headers=headers)
            latency = time.time() - start_time
            
            if resp.status_code == 200:
                try:
                    print("✓ Groq Connected")
                    print(f"Model: {model}")
                    print(f"Latency: {latency:.2f}s")
                except UnicodeEncodeError:
                    print("[OK] Groq Connected")
                    print(f"Model: {model}")
                    print(f"Latency: {latency:.2f}s")
                logger.info(f"Groq verified successfully: model={model}, latency={latency:.2f}s")
                return True
            else:
                reason = f"HTTP {resp.status_code}"
                try:
                    print("✗ Groq Connection Failed")
                    print(f"Reason: {reason}")
                except UnicodeEncodeError:
                    print("[ERR] Groq Connection Failed")
                    print(f"Reason: {reason}")
                logger.error(f"Groq connection failed: {reason}")
                return False
    except Exception as e:
        reason = f"{type(e).__name__}: {str(e)}"
        try:
            print("✗ Groq Connection Failed")
            print(f"Reason: {reason}")
        except UnicodeEncodeError:
            print("[ERR] Groq Connection Failed")
            print(f"Reason: {reason}")
        logger.error(f"Groq connection failed: {reason}")
        return False
