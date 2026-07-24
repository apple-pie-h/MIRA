import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { 
  Search, Sun, Moon, Bell, Menu, Plus, UploadCloud, MessageSquare, 
  HelpCircle, Scale, ShieldCheck, HeartHandshake, Eye, Sparkles, Check, Info
} from "lucide-react";

import Sidebar from "../components/Layout/Sidebar";
import ChatInterface from "../components/Chat/ChatInterface";
import UploadBox from "../components/Upload/UploadBox";
import OcrResult from "../components/OCR/OcrResult";
import DocumentScore from "../components/OCR/DocumentScore";
import SummaryBox from "../components/Common/SummaryBox";
import RelevantLaws from "../components/Laws/RelevantLaws";
import AdvisorGrid from "../components/Advisor/AdvisorGrid";
import RecentDocuments from "../components/Dashboard/RecentDocuments";
import PricingPlans from "../components/Plans/PricingPlans";
import DocumentServices from "../components/Documents/DocumentServices";
import { getLLMHealth } from "../services/api";
import { translations } from "../utils/translations";

export default function Dashboard({ onLogout, darkMode, toggleDarkMode, lang, toggleLanguage }) {
  const t = translations[lang] || translations.en;
  const [activeSection, setActiveSection] = useState("dashboard");
  const [searchQuery, setSearchQuery] = useState("");
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [llmHealth, setLlmHealth] = useState({ provider: "groq", status: "checking" });
  
  // Notification menu states
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [notifications, setNotifications] = useState([
    { id: 1, text: "System Online: Groq LLM connected", time: "Just now", unread: true },
    { id: 2, text: "Tesseract OCR engine successfully loaded", time: "2m ago", unread: true },
    { id: 3, text: "Welcome to MIRA Portal", time: "10m ago", unread: false }
  ]);

  // Main active RAG results state
  const [currentOcrText, setCurrentOcrText] = useState("");
  const [currentSummary, setCurrentSummary] = useState("");
  const [currentLaws, setCurrentLaws] = useState([]);
  const [currentClarityScore, setCurrentClarityScore] = useState(null);
  const [currentIntegrityChecks, setCurrentIntegrityChecks] = useState([]);
  const [uploadedFiles, setUploadedFiles] = useState([]);

  // Ensure dashboard opens scrolled to the top
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "smooth" });
    setActiveSection("dashboard");
  }, []);

  // Fetch API health
  useEffect(() => {
    const checkHealth = async () => {
      try {
        const health = await getLLMHealth();
        setLlmHealth(health);
      } catch (err) {
        setLlmHealth({ provider: "groq", status: "fallback" });
      }
    };
    checkHealth();
  }, []);

  const handleNavigate = (id) => {
    setActiveSection(id);
    setMobileMenuOpen(false);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const handleUploadSuccess = (data) => {
    setCurrentOcrText(data.extracted_text);
    setCurrentSummary(data.summary || data.ai_explanation);
    setCurrentLaws(data.citations);
    setCurrentClarityScore(data.clarity_score || null);
    setCurrentIntegrityChecks(data.integrity_checks || []);
    
    const newFile = {
      filename: data.filename,
      date: new Date().toLocaleDateString("en-US", {
        month: "short",
        day: "numeric",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit"
      }),
      extracted_text: data.extracted_text,
      ai_explanation: data.summary || data.ai_explanation,
      citations: data.citations,
      clarity_score: data.clarity_score || null,
      integrity_checks: data.integrity_checks || []
    };

    setUploadedFiles((prev) => [newFile, ...prev]);

    // Push new notification
    const newNotif = {
      id: Date.now(),
      text: `Processed document: ${data.filename}`,
      time: "Just now",
      unread: true
    };
    setNotifications((prev) => [newNotif, ...prev]);

    // Switch view to document upload/analysis tab
    setActiveSection("upload");
  };

  const handleSelectRecentDoc = (doc) => {
    setCurrentOcrText(doc.extracted_text);
    setCurrentSummary(doc.ai_explanation);
    setCurrentLaws(doc.citations);
    setCurrentClarityScore(doc.clarity_score || null);
    setCurrentIntegrityChecks(doc.integrity_checks || []);
    setActiveSection("upload");
  };

  const handleQuickQuestion = (q) => {
    const chatInput = document.querySelector("form input[type='text']");
    if (chatInput) {
      chatInput.value = q;
      const event = new Event("input", { bubbles: true });
      chatInput.dispatchEvent(event);
    }
    handleNavigate("chat");
  };

  const markAllRead = () => {
    setNotifications((prev) => prev.map((n) => ({ ...n, unread: false })));
  };

  const unreadCount = notifications.filter((n) => n.unread).length;

  return (
    <div className="flex bg-bg-soft dark:bg-bg-dark min-h-screen text-stone-800 dark:text-stone-200 transition-colors duration-300 font-sans">
      {/* Sidebar for Desktop */}
      <div className="hidden lg:block">
        <Sidebar
          activeSection={activeSection}
          onNavigate={handleNavigate}
          darkMode={darkMode}
          toggleDarkMode={toggleDarkMode}
          onLogout={onLogout}
          lang={lang}
        />
      </div>

      {/* Main Panel */}
      <div className="flex-grow flex flex-col min-w-0">
        {/* Top Header Search & Status bar */}
        <header className="sticky top-0 bg-white/80 dark:bg-card-dark/80 backdrop-blur-md border-b border-stone-200/50 dark:border-border-dark px-6 py-4 flex items-center justify-between z-30 transition-colors duration-300">
          <div className="flex items-center space-x-4">
            <button
              onClick={() => setMobileMenuOpen(true)}
              className="lg:hidden p-2 text-stone-500 hover:bg-stone-100 dark:hover:bg-stone-800 rounded-xl"
            >
              <Menu className="h-5 w-5" />
            </button>
          </div>

          <div className="flex items-center space-x-4 relative">
            {/* Language Switch Button */}
            <button
              onClick={toggleLanguage}
              className="px-3 py-1.5 bg-stone-100 dark:bg-stone-850 border border-stone-200/40 dark:border-border-dark rounded-full text-xs font-bold text-stone-600 dark:text-stone-300 hover:bg-stone-200 dark:hover:bg-stone-800 transition-colors flex items-center space-x-1"
              title="Switch Language / भाषा परिवर्तन"
            >
              <span>🌐</span>
              <span>{lang === "en" ? "नेपाली" : "English"}</span>
            </button>

            {/* API Endpoint status badge */}
            <div className="hidden sm:flex items-center space-x-1.5 px-3 py-1 bg-stone-100 dark:bg-stone-850 border border-stone-200/40 dark:border-border-dark rounded-full text-[10px] font-medium text-stone-500 dark:text-stone-400">
              <span className={`w-1.5 h-1.5 rounded-full ${llmHealth.status === "connected" ? "bg-green-500" : "bg-yellow-500"}`} />
              <span>LLM: {llmHealth.provider.toUpperCase()} ({llmHealth.status})</span>
            </div>
            
            <button
              onClick={toggleDarkMode}
              className="lg:hidden p-2 text-stone-500 hover:bg-stone-100 dark:hover:bg-stone-800 rounded-xl"
            >
              {darkMode ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
            </button>
            
            {/* Notifications Button & Dropdown */}
            <div className="relative">
              <button
                onClick={() => setNotificationsOpen(!notificationsOpen)}
                className={`p-2 text-stone-500 hover:bg-stone-100 dark:hover:bg-stone-800 rounded-xl relative transition-colors ${
                  notificationsOpen ? "bg-stone-100 dark:bg-stone-800" : ""
                }`}
              >
                <Bell className="h-5 w-5" />
                {unreadCount > 0 && (
                  <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-accent rounded-full animate-pulse" />
                )}
              </button>

              <AnimatePresence>
                {notificationsOpen && (
                  <>
                    <div className="fixed inset-0 z-40" onClick={() => setNotificationsOpen(false)} />
                    <motion.div
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: 10 }}
                      transition={{ duration: 0.15 }}
                      className="absolute right-0 mt-2 w-80 bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark rounded-2xl shadow-xl z-50 overflow-hidden font-sans"
                    >
                      <div className="p-4 border-b border-stone-100 dark:border-border-dark flex items-center justify-between bg-stone-50/50 dark:bg-stone-800/10">
                        <span className="text-xs font-bold text-stone-900 dark:text-white">Recent Activities</span>
                        {unreadCount > 0 && (
                          <button
                            onClick={markAllRead}
                            className="text-[10px] text-primary hover:underline font-semibold flex items-center space-x-1"
                          >
                            <Check className="h-3 w-3" />
                            <span>Mark read</span>
                          </button>
                        )}
                      </div>
                      <div className="max-h-64 overflow-y-auto">
                        {notifications.map((n) => (
                          <div
                            key={n.id}
                            className={`p-3.5 border-b border-stone-50 dark:border-border-dark/20 flex items-start space-x-2.5 text-xs hover:bg-stone-50/30 dark:hover:bg-stone-800/10 transition-colors ${
                              n.unread ? "bg-primary/5 dark:bg-primary/5 font-medium" : ""
                            }`}
                          >
                            <Info className="h-4.5 w-4.5 text-primary flex-shrink-0 mt-0.5" />
                            <div className="space-y-0.5">
                              <p className="text-stone-700 dark:text-stone-300">{n.text}</p>
                              <p className="text-[10px] text-stone-400">{n.time}</p>
                            </div>
                          </div>
                        ))}
                      </div>
                    </motion.div>
                  </>
                )}
              </AnimatePresence>
            </div>

            {/* User Avatar */}
            <div className="flex items-center space-x-2 border-l border-stone-200/50 dark:border-border-dark pl-4 h-6">
              <div className="w-8 h-8 rounded-full bg-primary/10 text-primary flex items-center justify-center font-bold text-xs select-none">
                {lang === "en" ? "DU" : "यु"}
              </div>
              <span className="hidden sm:inline text-xs font-semibold text-stone-700 dark:text-stone-300">{t.guestProfile}</span>
            </div>
          </div>
        </header>

        {/* Scrollable Dashboard Viewport Area */}
        <main className="p-6 md:p-8 space-y-8 overflow-y-auto max-w-7xl mx-auto w-full flex-grow">
          <AnimatePresence mode="wait">
            {activeSection === "dashboard" && (
              <motion.div
                key="dashboard-view"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.2 }}
                className="space-y-8"
              >
                {/* Welcome Header Hero */}
                <div className="bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark card-rounded p-6 sm:p-8 shadow-sm flex flex-col md:flex-row justify-between items-start md:items-center gap-6 transition-colors duration-300 relative overflow-hidden">
                  <div className="absolute top-0 right-0 bg-primary/5 w-48 h-48 rounded-full blur-3xl" />
                  <div className="space-y-2 relative">
                    <div className="flex items-center space-x-2 text-xs font-semibold text-primary uppercase">
                      <Sparkles className="h-4 w-4" />
                      <span>{lang === "en" ? "Welcome to MIRA" : "महिरामा स्वागत छ"}</span>
                    </div>
                    <h2 className="text-2xl sm:text-3xl font-extrabold font-serif text-stone-900 dark:text-white">
                      {lang === "en" ? "Namaste, Legal Citizen" : "नमस्ते, कानून सचेत नागरिक"}
                    </h2>
                    <p className="text-stone-500 dark:text-stone-400 text-sm max-w-md">
                      {lang === "en" 
                        ? "Upload civic deeds, notices, or contracts to simplify them, query the Land Law RAG Assistant, or consult certified local advocates."
                        : "नागरिक लिखत, सूचना वा सम्झौताहरू सरलीकरण गर्न अपलोड गर्नुहोस्, भूमि कानून RAG सहायकलाई सोध्नुहोस्, वा प्रमाणित कानूनी सल्लाहकारहरूसँग परामर्श गर्नुहोस्।"}
                    </p>
                  </div>

                  {/* Quick Actions Panel */}
                  <div className="flex flex-wrap gap-3 w-full md:w-auto relative">
                    <button
                      onClick={() => handleNavigate("upload")}
                      className="px-5 py-3 bg-primary hover:bg-primary-hover text-white text-xs font-bold rounded-2xl shadow-md transition-all duration-200 flex items-center space-x-2"
                    >
                      <UploadCloud className="h-4 w-4" />
                      <span>{lang === "en" ? "Upload PDF" : "कागजात अपलोड गर्नुहोस्"}</span>
                    </button>
                    <button
                      onClick={() => handleNavigate("chat")}
                      className="px-5 py-3 bg-accent hover:bg-accent-hover text-white text-xs font-bold rounded-2xl shadow-md transition-all duration-200 flex items-center space-x-2"
                    >
                      <MessageSquare className="h-4 w-4" />
                      <span>{lang === "en" ? "Ask AI Assistant" : "AI सहायकसँग सोध्नुहोस्"}</span>
                    </button>
                  </div>
                </div>

                {/* Dashboard Stats Metrics Grid */}
                <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
                  <div className="bg-white dark:bg-card-dark p-5 rounded-2xl border border-stone-200/50 dark:border-border-dark flex items-center space-x-4">
                    <div className="p-3 bg-primary/10 text-primary rounded-xl">
                      <UploadCloud className="h-5 w-5" />
                    </div>
                    <div>
                      <div className="text-xs text-stone-400">{lang === "en" ? "Scanned Deeds" : "स्क्यान गरिएका कागजातहरू"}</div>
                      <div className="text-lg font-bold text-stone-900 dark:text-white">{uploadedFiles.length}</div>
                    </div>
                  </div>
                  <div className="bg-white dark:bg-card-dark p-5 rounded-2xl border border-stone-200/50 dark:border-border-dark flex items-center space-x-4">
                    <div className="p-3 bg-accent/10 text-accent rounded-xl">
                      <MessageSquare className="h-5 w-5" />
                    </div>
                    <div>
                      <div className="text-xs text-stone-400">{lang === "en" ? "RAG Chat System" : "RAG च्याट प्रणाली"}</div>
                      <div className="text-lg font-bold text-stone-900 dark:text-white">{lang === "en" ? "Active" : "सक्रिय"}</div>
                    </div>
                  </div>
                  <div className="bg-white dark:bg-card-dark p-5 rounded-2xl border border-stone-200/50 dark:border-border-dark flex items-center space-x-4">
                    <div className="p-3 bg-green-500/10 text-green-600 dark:text-green-400 rounded-xl">
                      <ShieldCheck className="h-5 w-5" />
                    </div>
                    <div>
                      <div className="text-xs text-stone-400">{t.statConnection}</div>
                      <div className="text-lg font-bold text-stone-900 dark:text-white">{t.statSecure}</div>
                    </div>
                  </div>
                  <div className="bg-white dark:bg-card-dark p-5 rounded-2xl border border-stone-200/50 dark:border-border-dark flex items-center space-x-4">
                    <div className="p-3 bg-red-500/10 text-red-500 rounded-xl">
                      <HeartHandshake className="h-5 w-5" />
                    </div>
                    <div>
                      <div className="text-xs text-stone-400">{t.statMarketplace}</div>
                      <div className="text-lg font-bold text-stone-900 dark:text-white">{t.statAdvisorsCount}</div>
                    </div>
                  </div>
                </div>

                {/* History Section directly on Dashboard */}
                <RecentDocuments list={uploadedFiles} onSelect={handleSelectRecentDoc} />
              </motion.div>
            )}

            {activeSection === "chat" && (
              <motion.div
                key="chat-view"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.2 }}
              >
                <ChatInterface lang={lang} />
              </motion.div>
            )}

            {activeSection === "upload" && (
              <motion.div
                key="upload-view"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.2 }}
                className="space-y-8"
              >
                <UploadBox onUploadSuccess={handleUploadSuccess} lang={lang} />

                {(currentOcrText || currentSummary) && (
                  <div className="space-y-8 animate-fade-in">
                    <DocumentScore score={currentClarityScore} checks={currentIntegrityChecks} />
                    <SummaryBox text={currentSummary} />
                    <OcrResult text={currentOcrText} />
                    <RelevantLaws sections={currentLaws} />
                  </div>
                )}
              </motion.div>
            )}

            {activeSection === "advisors" && (
              <motion.div
                key="advisors-view"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.2 }}
              >
                <AdvisorGrid lang={lang} />
              </motion.div>
            )}

            {activeSection === "history" && (
              <motion.div
                key="history-view"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.2 }}
              >
                <RecentDocuments list={uploadedFiles} onSelect={handleSelectRecentDoc} />
              </motion.div>
            )}

            {activeSection === "plans" && (
              <motion.div
                key="plans-view"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.2 }}
              >
                <PricingPlans lang={lang} />
              </motion.div>
            )}

            {activeSection === "documents" && (
              <motion.div
                key="documents-view"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.2 }}
              >
                <DocumentServices lang={lang} />
              </motion.div>
            )}
          </AnimatePresence>

          {/* Core App Footer Disclaimer */}
          <div className="border-t border-stone-200/50 dark:border-border-dark pt-8 text-[11px] text-stone-400 dark:text-stone-500 leading-relaxed max-w-4xl mx-auto">
            Disclaimer: MIRA does not replace lawyers, courts, or licensed legal professionals. It provides AI-assisted legal education and procedural guidance grounded in Nepal's laws. While we strive for accuracy, users should consult qualified legal professionals for complex, high-risk, or legally binding matters.
          </div>
        </main>
      </div>

      {/* Floating Action Button (FAB) Bottom Right */}
      <div className="fixed bottom-6 right-6 z-40">
        <button
          onClick={() => handleNavigate("chat")}
          className="p-4 bg-primary hover:bg-primary-hover text-white rounded-full shadow-lg shadow-primary/30 transition-transform duration-200 hover:scale-105 flex items-center space-x-2"
          title="Open AI Chat Assistant"
        >
          <MessageSquare className="h-5 w-5" />
          <span className="text-xs font-bold pr-1 hidden sm:inline">Ask AI</span>
        </button>
      </div>

      {/* Mobile Drawer Menu Sidebar Overlay */}
      <AnimatePresence>
        {mobileMenuOpen && (
          <div className="fixed inset-0 z-50 flex lg:hidden">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setMobileMenuOpen(false)}
              className="fixed inset-0 bg-stone-900/60 backdrop-blur-sm"
            />
            <motion.div
              initial={{ x: "-100%" }}
              animate={{ x: 0 }}
              exit={{ x: "-100%" }}
              transition={{ type: "spring", bounce: 0.1, duration: 0.3 }}
              className="relative w-64 max-w-xs flex"
            >
              <Sidebar
                activeSection={activeSection}
                onNavigate={handleNavigate}
                darkMode={darkMode}
                toggleDarkMode={toggleDarkMode}
                onLogout={onLogout}
                lang={lang}
              />
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
