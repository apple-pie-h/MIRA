import React, { useState, useEffect } from "react";
import Landing from "./pages/Landing";
import Dashboard from "./pages/Dashboard";
import FloatingChatbot from "./components/Chat/FloatingChatbot";

function App() {
  const [currentView, setCurrentView] = useState("landing");
  const [darkMode, setDarkMode] = useState(false);
  const [lang, setLang] = useState("en");

  // Initialize theme on mount
  useEffect(() => {
    const savedTheme = localStorage.getItem("darkMode");
    let isDark = false;
    if (savedTheme !== null) {
      isDark = savedTheme === "true";
    } else {
      isDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    }
    setDarkMode(isDark);
    if (isDark) {
      document.documentElement.classList.add("dark");
    } else {
      document.documentElement.classList.remove("dark");
    }
  }, []);

  const handleTryNow = () => {
    setCurrentView("dashboard");
  };

  const handleLogout = () => {
    setCurrentView("landing");
  };

  const toggleDarkMode = () => {
    const nextDark = !darkMode;
    setDarkMode(nextDark);
    localStorage.setItem("darkMode", String(nextDark));
    if (nextDark) {
      document.documentElement.classList.add("dark");
    } else {
      document.documentElement.classList.remove("dark");
    }
  };

  const toggleLanguage = () => {
    setLang(lang === "en" ? "ne" : "en");
  };

  return (
    <>
      {currentView === "landing" ? (
        <>
          <Landing
            onTryNow={handleTryNow}
            darkMode={darkMode}
            toggleDarkMode={toggleDarkMode}
            lang={lang}
            toggleLanguage={toggleLanguage}
          />
          <FloatingChatbot lang={lang} />
        </>
      ) : (
        <Dashboard
          onLogout={handleLogout}
          darkMode={darkMode}
          toggleDarkMode={toggleDarkMode}
          lang={lang}
          toggleLanguage={toggleLanguage}
        />
      )}
    </>
  );
}

export default App;
