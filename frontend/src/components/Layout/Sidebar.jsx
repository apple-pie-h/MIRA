import React from "react";
import { LayoutDashboard, MessageSquare, UploadCloud, FileSearch, Users, History, Settings, LogOut, Moon, Sun, CreditCard, FileText } from "lucide-react";
import Logo from "../Common/Logo";
import { translations } from "../../utils/translations";

export default function Sidebar({ activeSection, onNavigate, darkMode, toggleDarkMode, onLogout, lang = "en" }) {
  const t = translations[lang] || translations.en;
  
  const menuItems = [
    { id: "dashboard", label: t.dashboard, icon: LayoutDashboard },
    { id: "upload", label: t.upload, icon: UploadCloud },
    { id: "chat", label: t.chat, icon: MessageSquare },
    { id: "advisors", label: t.advisors, icon: Users },
    { id: "plans", label: t.plans, icon: CreditCard },
    { id: "documents", label: t.documents, icon: FileText },
  ];

  return (
    <aside className="w-64 bg-white dark:bg-card-dark border-r border-stone-200/60 dark:border-border-dark flex flex-col justify-between h-screen sticky top-0 transition-colors duration-300">
      <div className="flex flex-col">
        {/* Brand Header */}
        <div className="px-6 py-6 border-b border-stone-100 dark:border-border-dark flex items-center justify-between">
          <div className="flex items-center space-x-2.5">
            <Logo className="h-7 w-7 text-primary" />
            <span className="text-lg font-bold font-serif text-primary tracking-tight">MIRA</span>
          </div>
        </div>

        {/* Navigation Items */}
        <nav className="p-4 space-y-1">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeSection === item.id;
            return (
              <button
                key={item.id}
                onClick={() => onNavigate(item.id)}
                className={`w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-medium transition-all duration-200 ${
                  isActive
                    ? "bg-primary text-white shadow-md shadow-primary/20"
                    : "text-stone-600 dark:text-stone-300 hover:bg-stone-50 dark:hover:bg-stone-800/40"
                }`}
              >
                <Icon className="h-5 w-5 flex-shrink-0" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      {/* Sidebar Footer Controls */}
      <div className="p-4 border-t border-stone-100 dark:border-border-dark space-y-2">
        <button
          onClick={toggleDarkMode}
          className="w-full flex items-center justify-between px-4 py-3 rounded-2xl text-sm font-medium text-stone-600 dark:text-stone-300 hover:bg-stone-50 dark:hover:bg-stone-800/40 transition-colors"
        >
          <div className="flex items-center space-x-3">
            {darkMode ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
            <span>{darkMode ? t.lightMode : t.darkMode}</span>
          </div>
          <div className={`w-8 h-4 rounded-full p-0.5 transition-colors ${darkMode ? "bg-primary" : "bg-stone-200"}`}>
            <div className={`w-3 h-3 rounded-full bg-white transition-transform ${darkMode ? "translate-x-4" : ""}`} />
          </div>
        </button>

        <button
          onClick={onLogout}
          className="w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-bold text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/20 transition-colors"
        >
          <LogOut className="h-5 w-5" />
          <span>{t.logout}</span>
        </button>
      </div>
    </aside>
  );
}
