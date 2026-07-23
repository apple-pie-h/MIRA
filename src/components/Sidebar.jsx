import React from 'react';

export default function Sidebar() {
  return (
    <aside className="w-64 min-h-screen bg-[#f8fafc] border-r border-slate-200 flex flex-col justify-between select-none">
      {/* Top Section */}
      <div>
        {/* Logo & Branding Header */}
        <div className="p-5 border-b border-slate-200/80">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 bg-[#0c1e36] rounded-lg flex items-center justify-center text-white shadow-sm">
              {/* Scales of Justice Icon */}
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth="2"
                  d="M3 6l9-4 9 4M3 6v14m18-14v14M3 20h18M12 2v18M8 10l-3 4h6l-3-4zm8 0l-3 4h6l-3-4z"
                />
              </svg>
            </div>
            <span className="text-2xl font-serif text-[#0c1e36] tracking-tight">
              Clausely
            </span>
          </div>
          <p className="mt-1.5 text-xs font-mono text-slate-500 tracking-wide">
            Contract Intelligence
          </p>
        </div>

        {/* Primary Navigation Links */}
        <nav className="p-3 space-y-1">
          <a
            href="#dashboard"
            className="flex items-center gap-3 px-3 py-2 text-sm font-semibold text-slate-800 rounded-md hover:bg-slate-200/50 transition-colors"
          >
            <svg className="w-4 h-4 text-slate-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
            </svg>
            Dashboard
          </a>

          <a
            href="#upload"
            className="flex items-center gap-3 px-3 py-2 text-sm font-semibold text-slate-800 rounded-md hover:bg-slate-200/50 transition-colors"
          >
            <svg className="w-4 h-4 text-slate-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
            </svg>
            Upload Contract
          </a>
        </nav>

        <div className="my-2 border-t border-slate-200/80" />

        {/* Categories Section */}
        <div className="px-3 py-2">
          <div className="flex items-center justify-between px-3 py-1.5 mb-1">
            <span className="text-[11px] font-mono uppercase tracking-wider text-slate-500 font-semibold">
              CATEGORIES
            </span>
            <button className="text-slate-400 hover:text-slate-600 font-bold text-base leading-none">
              +
            </button>
          </div>

          <div className="space-y-1">
            {/* Work Contracts */}
            <a
              href="#work-contracts"
              className="flex items-center justify-between px-3 py-2 text-sm font-semibold text-slate-800 rounded-md hover:bg-slate-200/50 transition-colors"
            >
              <div className="flex items-center gap-2.5">
                <span className="w-2 h-2 rounded-full bg-blue-600"></span>
                <span>Work Contracts</span>
              </div>
              <span className="font-mono text-xs text-slate-500">1</span>
            </a>

            {/* Vendor Agreements (Active State) */}
            <a
              href="#vendor-agreements"
              className="flex items-center justify-between px-3 py-2 text-sm font-semibold text-white bg-[#0a1220] rounded-md shadow-sm"
            >
              <div className="flex items-center gap-2.5">
                <span className="w-2 h-2 rounded-full bg-purple-500"></span>
                <span>Vendor Agreements</span>
              </div>
              <span className="font-mono text-xs text-slate-300">2</span>
            </a>

            {/* Legal Documents */}
            <a
              href="#legal-documents"
              className="flex items-center justify-between px-3 py-2 text-sm font-semibold text-slate-800 rounded-md hover:bg-slate-200/50 transition-colors"
            >
              <div className="flex items-center gap-2.5">
                <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                <span>Legal Documents</span>
              </div>
              <span className="font-mono text-xs text-slate-500">2</span>
            </a>

            {/* New Category Link */}
            <button className="flex items-center gap-2 px-3 py-2 text-sm text-slate-500 hover:text-slate-800 transition-colors w-full text-left font-medium">
              <span className="text-base leading-none">+</span>
              New Category
            </button>
          </div>
        </div>
      </div>

      {/* Bottom Summary Section */}
      <div className="p-4 border-t border-slate-200/80 font-mono text-sm space-y-2">
        <div className="flex justify-between items-center">
          <span className="text-slate-500">Total</span>
          <span className="font-bold text-slate-900">5</span>
        </div>
        <div className="flex justify-between items-center">
          <span className="text-amber-600">Expiring</span>
          <span className="font-bold text-amber-600">1</span>
        </div>
        <div className="flex justify-between items-center">
          <span className="text-red-600">High Risk</span>
          <span className="font-bold text-red-600">2</span>
        </div>
      </div>
    </aside>
  );
}   