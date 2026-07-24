import React, { useState, useRef, useEffect } from "react";
import { Send, Bot, User, Loader2, Sparkles, BookOpen } from "lucide-react";
import { postChat } from "../../services/api";

export default function ChatInterface({ onNewAnalysis }) {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: "Hello! I am MIRA, specializing in Nepal's Lands Act, 2021 (1964). Ask me about ceiling limits, boundary disputes, tenancy rights (Moha), or partition division.",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userQuery = input.trim();
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: userQuery }]);
    setLoading(true);

    try {
      // Query the chat endpoint which calls answer_query
      const res = await postChat(userQuery);
      
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: res.answer,
          citations: res.citations || [],
          debugInfo: res.debug_info || null
        },
      ]);

      // If citations or context were retrieved, trigger dashboard callbacks to update sections
      if (onNewAnalysis && (res.citations || res.context_used)) {
        onNewAnalysis({
          query: res.query,
          answer: res.answer,
          citations: res.citations || [],
          context_used: res.context_used || [],
          debug_info: res.debug_info || null
        });
      }
    } catch (err) {
      console.error(err);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Sorry, I encountered an issue generating a response. Please check your network connection or try again later.",
          error: true
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const parseMarkdown = (text) => {
    if (!text) return "";
    return text.split("\n").map((line, idx) => {
      let formatted = line.replace(/\*\*(.*?)\*\*/g, "<strong class='font-bold text-stone-900 dark:text-white'>$1</strong>");
      if (formatted.trim().startsWith("- ")) {
        return (
          <li key={idx} className="list-disc list-inside text-sm text-stone-750 dark:text-stone-300 ml-4 my-1 leading-relaxed">
            <span dangerouslySetInnerHTML={{ __html: formatted.replace("- ", "") }} />
          </li>
        );
      }
      return (
        <p
          key={idx}
          dangerouslySetInnerHTML={{ __html: formatted }}
          className="text-sm my-1.5 leading-relaxed text-stone-750 dark:text-stone-300"
        />
      );
    });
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
            <h3 className="font-bold text-stone-900 dark:text-white font-serif">Legal Chatbot</h3>
            <p className="text-xs text-stone-500 dark:text-stone-400">Nepali Land Laws Assistant</p>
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
                <div className="p-2 bg-primary/10 text-primary rounded-xl mt-0.5">
                  <Bot className="h-5 w-5" />
                </div>
              )}
              <div className="max-w-[80%] space-y-2">
                <div
                  className={`p-4 rounded-3xl ${
                    isUser
                      ? "bg-primary text-white"
                      : "bg-stone-50 dark:bg-stone-800/40 border border-stone-200/30 dark:border-border-dark"
                  }`}
                >
                  {isUser ? (
                    <p className="text-sm leading-relaxed">{msg.content}</p>
                  ) : (
                    <div>
                      {parseMarkdown(msg.content)}
                      <p className="text-[10px] text-stone-400 dark:text-stone-500 mt-3 pt-3 border-t border-stone-200/30 dark:border-border-dark leading-relaxed font-sans">
                        Disclaimer: MIRA does not replace lawyers, courts, or licensed legal professionals. It provides AI-assisted legal education and procedural guidance grounded in Nepal's laws. While we strive for accuracy, users should consult qualified legal professionals for complex, high-risk, or legally binding matters.
                      </p>
                    </div>
                  )}
                </div>

                {/* Mildly Highlighted Citations block below response */}
                {!isUser && msg.citations && msg.citations.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 pl-2">
                    {msg.citations.map((cit, idx) => (
                      <span
                        key={idx}
                        className="inline-flex items-center space-x-1.5 px-3 py-1 bg-primary/5 dark:bg-primary/15 text-[11px] font-semibold rounded-full text-primary dark:text-accent border border-primary/20 dark:border-accent/25 shadow-sm"
                      >
                        <BookOpen className="h-3.5 w-3.5" />
                        <span>Section {cit.section_number}: {cit.title}</span>
                      </span>
                    ))}
                  </div>
                )}
                
                {/* Debug Info Details */}
                {!isUser && msg.debugInfo && (
                  <div className="text-[10px] text-stone-400 dark:text-stone-500 pl-2">
                    Response generated via {msg.debugInfo.groq_used ? "Groq API" : "Fallback Synthesizer"}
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
              <span className="text-xs text-stone-500 dark:text-stone-400">MIRA is analyzing Nepal Land Act...</span>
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
          placeholder="Ask a question (e.g. boundary disputes or tenancy rights)..."
          className="flex-grow px-5 py-3.5 bg-stone-50 dark:bg-stone-800/40 border border-stone-200/60 dark:border-border-dark rounded-full text-sm focus:outline-none focus:border-primary/50 text-stone-800 dark:text-white"
          disabled={loading}
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="p-3.5 bg-primary hover:bg-primary-hover disabled:bg-stone-200 dark:disabled:bg-stone-800 text-white rounded-full transition-colors"
        >
          <Send className="h-4.5 w-4.5" />
        </button>
      </form>
    </div>
  );
}
