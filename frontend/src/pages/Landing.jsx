import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Scale, MessageSquare, ScanLine, FileText, Compass, Users, CheckCircle2, ArrowRight, Sun, Moon, Mail, Lock, X, Loader2 } from "lucide-react";
import Logo from "../components/Common/Logo";

export default function Landing({ onTryNow, darkMode, toggleDarkMode }) {
  const [showLoginModal, setShowLoginModal] = useState(false);
  const [email, setEmail] = useState("demo.user@mira.np");
  const [password, setPassword] = useState("password123");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleLoginSubmit = (e) => {
    e.preventDefault();
    if (email === "demo.user@mira.np" && password === "password123") {
      setLoading(true);
      setError("");
      setTimeout(() => {
        setLoading(false);
        setShowLoginModal(false);
        onTryNow();
      }, 800);
    } else {
      setError("Invalid credentials. Please click 'Quick Sign-In as Demo User' for quick access.");
    }
  };

  const handleDemoLogin = () => {
    setEmail("demo.user@mira.np");
    setPassword("password123");
    setLoading(true);
    setError("");
    setTimeout(() => {
      setLoading(false);
      setShowLoginModal(false);
      onTryNow();
    }, 800);
  };

  const features = [
    {
      icon: ScanLine,
      title: "OCR Document Scanner",
      desc: "Extract text from any scanned legal notices, municipal announcements, or official contracts."
    },
    {
      icon: FileText,
      title: "Legal Document Simplifier",
      desc: "Translates complex archaic legal clauses into plain, understandable English and Nepali for ordinary citizens."
    },
    {
      icon: MessageSquare,
      title: "Land Law AI Chat",
      desc: "Instant conversational guidance utilizing RAG to answer queries grounded strictly in Nepal's land laws and tenancy regulations."
    },
    {
      icon: Compass,
      title: "Constitutional Mapping",
      desc: "Intelligent matching of parsed documents to specific fundamental citizen rights in the Constitution of Nepal."
    },
    {
      icon: Users,
      title: "Find Legal Advisors",
      desc: "Browse certified legal advocates and property advisors across Nepal's districts for formal consultations."
    }
  ];

  return (
    <div className="min-h-screen bg-bg-soft dark:bg-bg-dark text-stone-800 dark:text-stone-200 selection:bg-accent/30 flex flex-col font-sans transition-colors duration-300">
      {/* Header */}
      <header className="max-w-7xl mx-auto w-full px-6 py-6 flex items-center justify-between">
        <div className="flex items-center space-x-2.5">
          <Logo className="h-8 w-8 text-primary" />
          <span className="text-xl font-bold tracking-tight text-primary font-serif">MIRA</span>
        </div>
        <div className="flex items-center space-x-4">
          <button
            onClick={toggleDarkMode}
            className="p-2 text-stone-500 hover:bg-stone-100 dark:hover:bg-stone-800 rounded-xl transition-colors"
          >
            {darkMode ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
          </button>
          <button
            onClick={() => setShowLoginModal(true)}
            className="px-5 py-2.5 bg-primary hover:bg-primary-hover text-white font-medium rounded-full shadow-md transition-all duration-200 transform hover:scale-[1.02]"
          >
            Sign In
          </button>
        </div>
      </header>

      {/* Hero Section */}
      <main className="flex-grow max-w-4xl mx-auto w-full px-6 py-16 md:py-24 text-center flex flex-col items-center justify-center space-y-8">
        {/* Headline */}
        <div className="space-y-6 flex flex-col items-center">
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.1 }}
            className="text-4xl sm:text-5xl md:text-6xl font-extrabold tracking-tight leading-tight text-stone-900 dark:text-white font-serif max-w-3xl"
          >
            Simplifying Nepal's <span className="text-primary">Civic & Legal Documents</span>
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            className="text-stone-600 dark:text-stone-400 text-base md:text-lg max-w-2xl leading-relaxed font-sans"
          >
            MIRA (Making Information Readable & Accessible) bridges the gap between complex legal documents and the public. Upload notices, deeds, or official contracts to simplify them, and consult our Land RAG Assistant for specialized land reforms.
          </motion.p>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.3 }}
            className="flex flex-col sm:flex-row space-y-4 sm:space-y-0 sm:space-x-4 pt-4 justify-center"
          >
            <button
              onClick={() => setShowLoginModal(true)}
              className="px-8 py-4 bg-primary hover:bg-primary-hover text-white font-semibold rounded-full shadow-lg transition-all duration-200 transform hover:scale-[1.02] flex items-center justify-center space-x-2"
            >
              <span>Try Now</span>
              <ArrowRight className="h-5 w-5" />
            </button>
            <a
              href="#features"
              className="px-8 py-4 bg-white dark:bg-stone-800 hover:bg-stone-50 dark:hover:bg-stone-700/50 border border-stone-250 dark:border-border-dark text-stone-700 dark:text-stone-300 font-semibold rounded-full shadow-sm text-center transition-all duration-200"
            >
              Learn More
            </a>
          </motion.div>
        </div>
      </main>

      {/* Executive Summary Section */}
      <section className="bg-primary/5 dark:bg-stone-800/10 border-y border-stone-200/30 dark:border-border-dark py-12 transition-colors duration-300">
        <div className="max-w-4xl mx-auto px-6 text-center space-y-4">
          <h2 className="text-xs font-bold text-primary uppercase tracking-wider">Executive Summary</h2>
          <p className="text-base sm:text-lg text-stone-750 dark:text-stone-300 leading-relaxed font-sans">
            <strong>MIRA (Making Information Readable & Accessible)</strong> is an AI-powered platform that simplifies civic and administrative documents by transforming complex legal language into clear, actionable guidance. Using Tesseract OCR, citizen-focused language translation, and a RAG assistant for land-related laws, MIRA empowers citizens to understand any legal notice, know their rights, navigate legal procedures, and access trusted advisor support.
          </p>
        </div>
      </section>

      {/* Features Grid Section */}
      <section id="features" className="py-20 bg-white dark:bg-card-dark border-t border-stone-100 dark:border-border-dark transition-colors duration-300">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center max-w-3xl mx-auto space-y-4 mb-16">
            <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight font-serif text-stone-900 dark:text-white">
              Simplifying Civic & Legal Complexities
            </h2>
            <p className="text-stone-600 dark:text-stone-400 text-sm sm:text-base">
              Everything you need to navigate statutory procedures, simplify administrative documents, map constitutional rights, and consult with certified advocates.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.slice(0, 3).map((feature, i) => (
              <motion.div
                key={i}
                whileHover={{ y: -4 }}
                transition={{ duration: 0.2 }}
                className="bg-bg-soft dark:bg-stone-800/20 p-8 rounded-[24px] border border-stone-200/40 dark:border-border-dark hover:border-primary/25 hover:shadow-md transition-all duration-200"
              >
                <div className="p-3 bg-primary/10 text-primary w-fit rounded-2xl mb-6">
                  <feature.icon className="h-6 w-6" />
                </div>
                <h3 className="text-xl font-bold text-stone-900 dark:text-white mb-2 font-serif">{feature.title}</h3>
                <p className="text-stone-600 dark:text-stone-400 text-xs sm:text-sm leading-relaxed">{feature.desc}</p>
              </motion.div>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto mt-8">
            {features.slice(3).map((feature, i) => (
              <motion.div
                key={i + 3}
                whileHover={{ y: -4 }}
                transition={{ duration: 0.2 }}
                className="bg-bg-soft dark:bg-stone-800/20 p-8 rounded-[24px] border border-stone-200/40 dark:border-border-dark hover:border-primary/25 hover:shadow-md transition-all duration-200"
              >
                <div className="p-3 bg-primary/10 text-primary w-fit rounded-2xl mb-6">
                  <feature.icon className="h-6 w-6" />
                </div>
                <h3 className="text-xl font-bold text-stone-900 dark:text-white mb-2 font-serif">{feature.title}</h3>
                <p className="text-stone-600 dark:text-stone-400 text-xs sm:text-sm leading-relaxed">{feature.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Platform Capabilities Section */}
      <section className="py-20 bg-bg-soft dark:bg-bg-dark transition-colors duration-300">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center max-w-3xl mx-auto space-y-4 mb-16">
            <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight font-serif text-stone-900 dark:text-white">
              Platform Capabilities
            </h2>
            <p className="text-stone-600 dark:text-stone-400">
              MIRA runs on two isolated AI engines to deliver secure, grounded, and verified legal information.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 relative">
            {/* Capability 1 */}
            <div className="bg-white dark:bg-card-dark p-8 rounded-[24px] shadow-sm border border-stone-200/50 dark:border-border-dark relative transition-colors duration-300">
              <div className="absolute top-6 right-6 text-5xl font-extrabold text-primary/10">01</div>
              <h3 className="text-lg font-bold text-stone-900 dark:text-white mb-3 font-serif">RAG Land Law AI</h3>
              <p className="text-stone-600 dark:text-stone-400 text-xs sm:text-sm leading-relaxed">
                Our main Retrieval-Augmented Generation (RAG) assistant is grounded strictly in Nepal's land laws. Explore tenancy rights, ceilings, and registry rules securely.
              </p>
            </div>
            {/* Capability 2 */}
            <div className="bg-white dark:bg-card-dark p-8 rounded-[24px] shadow-sm border border-stone-200/50 dark:border-border-dark relative transition-colors duration-300">
              <div className="absolute top-6 right-6 text-5xl font-extrabold text-primary/10">02</div>
              <h3 className="text-lg font-bold text-stone-900 dark:text-white mb-3 font-serif">OCR Document Analysis</h3>
              <p className="text-stone-600 dark:text-stone-400 text-xs sm:text-sm leading-relaxed">
                Scans administrative files using Tesseract OCR, detects language, simplifies complex legal text, and identifies fundamental citizen rights in the Constitution.
              </p>
            </div>
            {/* Capability 3 */}
            <div className="bg-white dark:bg-card-dark p-8 rounded-[24px] shadow-sm border border-stone-200/50 dark:border-border-dark relative transition-colors duration-300">
              <div className="absolute top-6 right-6 text-5xl font-extrabold text-primary/10">03</div>
              <h3 className="text-lg font-bold text-stone-900 dark:text-white mb-3 font-serif">Advisor Directory</h3>
              <p className="text-stone-600 dark:text-stone-400 text-xs sm:text-sm leading-relaxed">
                Bridges the gap to professional help. Browse verified property legal advisors across districts, with clear badge notices and consultation pricing disclosures.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-white dark:bg-card-dark border-t border-stone-100 dark:border-border-dark py-12 text-center text-sm text-stone-500 dark:text-stone-400 transition-colors duration-300">
        <div className="max-w-7xl mx-auto px-6 space-y-6">
          <div className="flex flex-col sm:flex-row justify-between items-center space-y-4 sm:space-y-0">
            <div className="flex items-center space-x-2.5">
              <Logo className="h-6 w-6 text-primary" />
              <span className="font-serif font-bold text-stone-850 dark:text-white">MIRA</span>
            </div>
            <div>© {new Date().getFullYear()} MIRA Nepal. All rights reserved.</div>
          </div>
          <div className="border-t border-stone-100 dark:border-border-dark pt-6 text-left text-[11px] leading-relaxed text-stone-400 dark:text-stone-500">
            Disclaimer: MIRA does not replace lawyers, courts, or licensed legal professionals. It provides AI-assisted legal education and procedural guidance grounded in Nepal's laws. While we strive for accuracy, users should consult qualified legal professionals for complex, high-risk, or legally binding matters.
          </div>
        </div>
      </footer>

      {/* Floating Login Modal */}
      <AnimatePresence>
        {showLoginModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setShowLoginModal(false)}
              className="absolute inset-0 bg-stone-900/60 backdrop-blur-sm"
            />

            <motion.div
              initial={{ scale: 0.95, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.95, opacity: 0 }}
              className="relative bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark w-full max-w-md p-8 rounded-[32px] shadow-2xl z-10 space-y-6 text-left transition-colors duration-300 font-sans"
            >
              <button
                onClick={() => setShowLoginModal(false)}
                className="absolute top-5 right-5 p-1 text-stone-400 hover:text-stone-600 dark:hover:text-stone-300 rounded-lg transition-colors"
              >
                <X className="h-5 w-5" />
              </button>

              <div className="text-center space-y-2">
                <div className="flex justify-center">
                  <Logo className="h-10 w-10 text-primary animate-pulse" />
                </div>
                <h3 className="text-xl font-bold font-serif text-stone-900 dark:text-white">Sign in to MIRA</h3>
                <p className="text-stone-500 dark:text-stone-400 text-xs">
                  Making Information Readable & Accessible
                </p>
              </div>

              {error && (
                <div className="p-3 bg-red-50 dark:bg-red-950/20 border border-red-200/50 dark:border-red-900/30 text-red-600 dark:text-red-400 text-xs rounded-xl font-medium">
                  {error}
                </div>
              )}

              <form onSubmit={handleLoginSubmit} className="space-y-4">
                <div className="space-y-1.5">
                  <label className="text-xs font-bold text-stone-400 uppercase tracking-wider">Email Address</label>
                  <div className="relative">
                    <Mail className="absolute left-3.5 top-3.5 h-4.5 w-4.5 text-stone-450" />
                    <input
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      required
                      className="w-full pl-11 pr-4 py-3 bg-stone-50 dark:bg-stone-850/40 border border-stone-200/60 dark:border-border-dark rounded-2xl text-xs focus:outline-none focus:border-primary/50 text-stone-850 dark:text-white"
                      placeholder="name@domain.com"
                    />
                  </div>
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-bold text-stone-400 uppercase tracking-wider">Password</label>
                  <div className="relative">
                    <Lock className="absolute left-3.5 top-3.5 h-4.5 w-4.5 text-stone-450" />
                    <input
                      type="password"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      required
                      className="w-full pl-11 pr-4 py-3 bg-stone-50 dark:bg-stone-850/40 border border-stone-200/60 dark:border-border-dark rounded-2xl text-xs focus:outline-none focus:border-primary/50 text-stone-850 dark:text-white"
                      placeholder="••••••••"
                    />
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full py-3.5 bg-primary hover:bg-primary-hover text-white text-xs font-bold rounded-2xl shadow-md transition-all duration-200 flex items-center justify-center space-x-2"
                >
                  {loading ? (
                    <Loader2 className="h-4.5 w-4.5 animate-spin text-white" />
                  ) : (
                    <span>Sign In</span>
                  )}
                </button>
              </form>

              <div className="relative flex py-2 items-center">
                <div className="flex-grow border-t border-stone-200/50 dark:border-border-dark/60"></div>
                <span className="flex-shrink mx-4 text-[10px] text-stone-400 uppercase font-bold tracking-wider">or bypass with demo</span>
                <div className="flex-grow border-t border-stone-200/50 dark:border-border-dark/60"></div>
              </div>

              <button
                onClick={handleDemoLogin}
                disabled={loading}
                className="w-full py-3.5 bg-amber-500/10 hover:bg-amber-500/20 border border-amber-500/20 text-amber-700 dark:text-amber-400 text-xs font-bold rounded-2xl transition-all duration-200"
              >
                Quick Sign-In as Demo User
              </button>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
