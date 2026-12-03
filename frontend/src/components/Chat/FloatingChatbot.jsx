import React, { useState, useRef, useEffect } from "react";
import { MessageSquare, X, Send, Bot, User, Loader2, Sparkles, AlertCircle, RotateCcw } from "lucide-react";
import { AnimatePresence, motion } from "framer-motion";
import { postChat, extractApiErrorMessage } from "../../services/api";
import { ChatMessageMarkdown, CitationPills } from "./ChatMessageContent";

const getInitialGreeting = (lang) =>
  lang === "en"
    ? "Namaste! Ask me any question about Nepal's Lands Act, tenancy rights, land ceilings, or registration."
    : "नमस्ते! मलाई नेपालको भूमि ऐन, मोहियानी हक, हदबन्दी सीमा, वा जग्गा दर्ता बारेमा कुनै पनि प्रश्न सोध्नुहोस्।";

export default function FloatingChatbot({ lang = "en", hidden = false }) {
  const [isOpen, setIsOpen] = useState(false);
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
  const inputRef = useRef(null);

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

  useEffect(() => {
    if (isOpen) {
      messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
      setTimeout(() => inputRef.current?.focus(), 120);
    }
  }, [isOpen, messages, loading]);

  const handleReset = () => {
    if (loading) return;
    setMessages([
      {
        role: "assistant",
        isGreeting: true,
        content: getInitialGreeting(lang),
      },
    ]);
  };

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
        },
      ]);
    } catch (err) {
      console.error("Floating chatbot error:", err);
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

  if (hidden) return null;

  return (
    <div className="fixed bottom-4 right-4 sm:bottom-6 sm:right-6 z-50 flex flex-col items-end font-sans">
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 16, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 16, scale: 0.96 }}
            transition={{ duration: 0.18 }}
            role="dialog"
            aria-label="MIRA AI Legal Chatbot"
            className="mb-3 w-[calc(100vw-2rem)] sm:w-[400px] h-[72vh] max-h-[560px] bg-white dark:bg-card-dark border border-stone-200/80 dark:border-border-dark rounded-[24px] shadow-2xl flex flex-col overflow-hidden"
          >
            {/* Header */}
            <div className="px-4 py-3.5 bg-primary text-white flex items-center justify-between flex-shrink-0">
              <div className="flex items-center space-x-2.5 min-w-0">
                <div className="p-1.5 bg-white/15 rounded-xl flex-shrink-0">
                  <Sparkles className="h-4 w-4" />
                </div>
                <div className="min-w-0">
                  <h3 className="font-bold text-sm font-serif truncate">
                    {lang === "en" ? "MIRA AI Assistant" : "महिरा AI सहायक"}
                  </h3>
                  <p className="text-[10px] text-white/80 truncate">
                    {lang === "en" ? "Nepal Lands Act RAG" : "नेपाल भूमि ऐन RAG"}
                  </p>
                </div>
              </div>
              <div className="flex items-center space-x-1 flex-shrink-0">
                <button
                  type="button"
                  onClick={handleReset}
                  disabled={loading}
                  title={lang === "en" ? "Clear conversation" : "वार्तालाप सफा गर्नुहोस्"}
                  aria-label="Clear conversation"
                  className="p-1.5 hover:bg-white/15 rounded-lg transition-colors disabled:opacity-50"
                >
                  <RotateCcw className="h-4 w-4" />
                </button>
                <button
                  type="button"
                  onClick={() => setIsOpen(false)}
                  title={lang === "en" ? "Close chat" : "च्याट बन्द गर्नुहोस्"}
                  aria-label="Close chatbot"
                  className="p-1.5 hover:bg-white/15 rounded-lg transition-colors"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
            </div>

            {/* Messages */}
            <div className="flex-grow overflow-y-auto p-4 space-y-3 bg-bg-soft/40 dark:bg-bg-dark/40">
              {messages.map((msg, idx) => {
                const isUser = msg.role === "user";
                return (
                  <div key={idx} className={`flex ${isUser ? "justify-end" : "justify-start"} items-start space-x-2`}>
                    {!isUser && (
                      <div
                        className={`p-1.5 rounded-lg mt-0.5 flex-shrink-0 ${
                          msg.error ? "bg-red-500/10 text-red-500" : "bg-primary/10 text-primary"
                        }`}
                      >
                        {msg.error ? <AlertCircle className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
                      </div>
                    )}

                    <div className="max-w-[84%] space-y-1.5">
                      <div
                        className={`p-3 rounded-2xl ${
                          isUser
                            ? "bg-primary text-white"
                            : msg.error
                            ? "bg-red-50 dark:bg-red-950/25 border border-red-200/70 dark:border-red-900/40 text-red-700 dark:text-red-300"
                            : "bg-white dark:bg-stone-800/70 border border-stone-200/50 dark:border-border-dark shadow-xs"
                        }`}
                      >
                        {isUser ? (
                          <p className="text-xs leading-relaxed whitespace-pre-wrap">{msg.content}</p>
                        ) : msg.error ? (
                          <p className="text-xs leading-relaxed font-medium">{msg.content}</p>
                        ) : (
                          <ChatMessageMarkdown text={msg.content} compact />
                        )}
                      </div>

                      {!isUser && !msg.error && (
                        <CitationPills citations={msg.citations} lang={lang} compact />
                      )}
                    </div>

                    {isUser && (
                      <div className="p-1.5 bg-stone-200/70 dark:bg-stone-800 text-stone-600 dark:text-stone-300 rounded-lg mt-0.5 flex-shrink-0">
                        <User className="h-4 w-4" />
                      </div>
                    )}
                  </div>
                );
              })}

              {loading && (
                <div className="flex justify-start items-start space-x-2">
                  <div className="p-1.5 bg-primary/10 text-primary rounded-lg">
                    <Bot className="h-4 w-4" />
                  </div>
                  <div className="bg-white dark:bg-stone-800/70 px-3.5 py-2.5 rounded-2xl border border-stone-200/50 dark:border-border-dark flex items-center space-x-2">
                    <Loader2 className="h-3.5 w-3.5 animate-spin text-primary" />
                    <span className="text-[11px] text-stone-500 dark:text-stone-400">
                      {lang === "en" ? "Searching Lands Act & generating answer..." : "भूमि ऐन खोजिँदै र उत्तर तयार हुँदैछ..."}
                    </span>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Input Form */}
            <form
              onSubmit={handleSend}
              className="p-3 bg-white dark:bg-card-dark border-t border-stone-200/60 dark:border-border-dark flex items-center space-x-2 flex-shrink-0"
            >
              <input
                ref={inputRef}
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder={lang === "en" ? "Ask about Nepal's land laws..." : "नेपालको भूमि कानून बारे सोध्नुहोस्..."}
                disabled={loading}
                className="flex-grow px-3.5 py-2.5 bg-stone-50 dark:bg-stone-800/40 border border-stone-200/70 dark:border-border-dark rounded-full text-xs focus:outline-none focus:border-primary/60 text-stone-800 dark:text-white disabled:opacity-60"
              />
              <button
                type="submit"
                disabled={loading || !input.trim()}
                aria-label="Send message"
                className="p-2.5 bg-primary hover:bg-primary-hover disabled:bg-stone-200 dark:disabled:bg-stone-800 text-white rounded-full transition-colors flex-shrink-0"
              >
                <Send className="h-4 w-4" />
              </button>
            </form>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Floating Toggle Button */}
      <button
        type="button"
        onClick={() => setIsOpen((prev) => !prev)}
        aria-expanded={isOpen}
        aria-label={isOpen ? "Close AI Chatbot" : "Open AI Chatbot"}
        className="p-3.5 sm:px-4 sm:py-3.5 bg-primary hover:bg-primary-hover text-white rounded-full shadow-lg shadow-primary/30 transition-transform duration-200 hover:scale-105 flex items-center space-x-2"
      >
        {isOpen ? <X className="h-5 w-5" /> : <MessageSquare className="h-5 w-5" />}
        <span className="text-xs font-bold pr-1 hidden sm:inline">
          {isOpen ? (lang === "en" ? "Close" : "बन्द") : (lang === "en" ? "Ask AI" : "AI सोध्नुहोस्")}
        </span>
      </button>
    </div>
  );
}
