import React, { useState, useRef, useEffect } from "react";
import { Send, Bot, User, Loader2, Sparkles, AlertCircle } from "lucide-react";
import { postChat, extractApiErrorMessage } from "../../services/api";
import { ChatMessageMarkdown, CitationPills } from "./ChatMessageContent";

const getInitialGreeting = (lang) =>
  lang === "en"
    ? "Hello! I am MIRA, specializing in Nepal's Lands Act, 2021 (1964). Ask me about ceiling limits, boundary disputes, tenancy rights (Moha), or partition division."
    : "नमस्ते! म महिरा (MIRA) हुँ, नेपालको भूमि ऐन, २०२१ (१९६४) मा विशेषज्ञता राख्दछु। मलाई हदबन्दी सीमा, सीमा विवाद, मोहियानी हक, वा अंशबन्डाको बारेमा सोध्नुहोस्।";

export default function ChatInterface({ onNewAnalysis, lang = "en" }) {
  const [messages, setMessages] = useState(() => [
    {
      role: "assistant",
      isGreeting: true,
      content: getInitialGreeting(lang),
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const submittingRef = useRef(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  useEffect(() => {
    if (messages.length === 1 && messages[0].isGreeting) {
      setMessages([
        {
          role: "assistant",
          isGreeting: true,
          content: getInitialGreeting(lang),
        },
      ]);
    }
  }, [lang]);

  const handleSend = async (e) => {
    e.preventDefault();
    const userQuery = input.trim();
    if (!userQuery || loading || submittingRef.current) return;

    submittingRef.current = true;
    const historyToSend = messages.filter((m) => !m.isGreeting && !m.error);

    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: userQuery }]);
    setLoading(true);

    try {
      const res = await postChat(userQuery, {
        history: historyToSend,
        topK: 5,
        language: lang,
      });

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: res.answer,
          citations: res.citations || [],
          debugInfo: res.debug_info || null,
        },
      ]);

      if (onNewAnalysis && (res.citations || res.context_used)) {
        onNewAnalysis({
          query: res.query,
          answer: res.answer,
          citations: res.citations || [],
          context_used: res.context_used || [],
          debug_info: res.debug_info || null,
        });
      }
    } catch (err) {
      console.error("Chat request failed:", err);
      const readableError = extractApiErrorMessage(err, lang);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: readableError,
          error: true,
        },
      ]);
    } finally {
      submittingRef.current = false;
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-[550px] bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark card-rounded shadow-sm overflow-hidden transition-colors duration-300">
      {/* Header */}
      <div className="px-6 py-4 bg-stone-50/50 dark:bg-stone-800/20 border-b border-stone-100 dark:border-border-dark flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-primary/10 text-primary rounded-xl">
            <Sparkles className="h-5 w-5" />
          </div>
          <div>
            <h3 className="font-bold text-stone-900 dark:text-white font-serif">
              {lang === "en" ? "Legal Chatbot" : "कानूनी च्याटबोट"}
            </h3>
            <p className="text-xs text-stone-500 dark:text-stone-400">
              {lang === "en" ? "Nepali Land Laws Assistant" : "नेपाली भूमि कानून सहायक"}
            </p>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-grow overflow-y-auto p-6 space-y-4">
        {messages.map((msg, i) => {
          const isUser = msg.role === "user";
          return (
            <div key={i} className={`flex ${isUser ? "justify-end" : "justify-start"} items-start space-x-3`}>
              {!isUser && (
                <div className={`p-2 rounded-xl mt-0.5 ${msg.error ? "bg-red-500/10 text-red-500" : "bg-primary/10 text-primary"}`}>
                  {msg.error ? <AlertCircle className="h-5 w-5" /> : <Bot className="h-5 w-5" />}
                </div>
              )}
              <div className="max-w-[82%] space-y-2">
                <div
                  className={`p-4 rounded-3xl ${
                    isUser
                      ? "bg-primary text-white"
                      : msg.error
                      ? "bg-red-50 dark:bg-red-950/20 border border-red-200/60 dark:border-red-900/30 text-red-700 dark:text-red-300"
                      : "bg-stone-50 dark:bg-stone-800/40 border border-stone-200/30 dark:border-border-dark"
                  }`}
                >
                  {isUser ? (
                    <p className="text-sm leading-relaxed">{msg.content}</p>
                  ) : msg.error ? (
                    <p className="text-sm leading-relaxed font-medium">{msg.content}</p>
                  ) : (
                    <div>
                      <ChatMessageMarkdown text={msg.content} />
                      <p className="text-[10px] text-stone-450 dark:text-stone-500 mt-3 pt-3 border-t border-stone-200/30 dark:border-border-dark leading-relaxed font-sans">
                        {lang === "en"
                          ? "Disclaimer: MIRA does not replace lawyers, courts, or licensed legal professionals. It provides AI-assisted legal education and procedural guidance grounded in Nepal's laws. While we strive for accuracy, users should consult qualified legal professionals for complex, high-risk, or legally binding matters."
                          : "अस्वीकरण: महिरा (MIRA) ले वकील, अदालत वा इजाजतपत्र प्राप्त कानूनी पेशेवरहरूलाई प्रतिस्थापन गर्दैन। यसले नेपालको कानूनमा आधारित AI-सहायता प्राप्त कानूनी शिक्षा र प्रक्रियागत मार्गदर्शन प्रदान गर्दछ। यद्यपि हामी शुद्धताको लागि प्रयास गर्छौं, प्रयोगकर्ताहरूले जटिल, उच्च-जोखिम, वा कानूनी रूपमा बाध्यकारी मामिलाहरूको लागि योग्य कानूनी पेशेवरहरूसँग परामर्श गर्नुपर्छ।"}
                      </p>
                    </div>
                  )}
                </div>

                {!isUser && !msg.error && (
                  <CitationPills citations={msg.citations} lang={lang} />
                )}

                {!isUser && !msg.error && msg.debugInfo && (
                  <div className="text-[10px] text-stone-400 dark:text-stone-500 pl-2">
                    {lang === "en"
                      ? `Response generated via Groq (${msg.debugInfo.model || "llama-3.3-70b-versatile"})`
                      : `प्रतिक्रिया Groq (${msg.debugInfo.model || "llama-3.3-70b-versatile"}) मार्फत सिर्जना गरियो`}
                  </div>
                )}
              </div>
              {isUser && (
                <div className="p-2 bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300 rounded-xl mt-0.5">
                  <User className="h-5 w-5" />
                </div>
              )}
            </div>
          );
        })}

        {loading && (
          <div className="flex justify-start items-start space-x-3">
            <div className="p-2 bg-primary/10 text-primary rounded-xl">
              <Bot className="h-5 w-5" />
            </div>
            <div className="bg-stone-50 dark:bg-stone-800/40 p-4 rounded-3xl border border-stone-200/30 dark:border-border-dark flex items-center space-x-2">
              <Loader2 className="h-4 w-4 animate-spin text-primary" />
              <span className="text-xs text-stone-500 dark:text-stone-400 font-sans">
                {lang === "en" ? "MIRA is analyzing Nepal Land Act..." : "महिरा (MIRA) नेपाल भूमि ऐनको विश्लेषण गर्दैछ..."}
              </span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Bar */}
      <form onSubmit={handleSend} className="p-4 border-t border-stone-100 dark:border-border-dark flex items-center space-x-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={lang === "en" ? "Ask a question (e.g. boundary disputes or tenancy rights)..." : "प्रश्न सोध्नुहोस् (जस्तै: सीमा विवाद वा मोहियानी हक)..."}
          className="flex-grow px-5 py-3.5 bg-stone-50 dark:bg-stone-800/40 border border-stone-200/60 dark:border-border-dark rounded-full text-sm focus:outline-none focus:border-primary/50 text-stone-800 dark:text-white"
          disabled={loading}
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          aria-label="Send message"
          className="p-3.5 bg-primary hover:bg-primary-hover disabled:bg-stone-200 dark:disabled:bg-stone-800 text-white rounded-full transition-colors"
        >
          <Send className="h-4.5 w-4.5" />
        </button>
      </form>
    </div>
  );
}
