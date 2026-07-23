import React, { useState } from 'react';

export default function HeaderNavigation() {
  const [searchQuery, setSearchQuery] = useState('');

  return (
    // Added a subtle shadowy background (bg-slate-100/80 with backdrop blur and soft shadow)
    <header className="w-full bg-slate-500/80 backdrop-blur-md border-t border-slate-200/80 shadow-md shadow-slate-900/5 px-6 py-4 flex items-center justify-between font-sans">
      {/* Title */}
      <h1 className="text-2xl font-serif text-[#0c1e36] tracking-tight">
        Vendor Agreements
      </h1>

      {/* Right Controls Container */}
      <div className="flex items-center gap-3">
        {/* Search Input Box */}
        <div className="relative flex items-center">
          <svg
            className="absolute left-3 w-4 h-4 text-slate-500 pointer-events-none"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth="2"
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search categories..."
            className="w-64 pl-9 pr-4 py-1.5 text-sm font-mono text-slate-700 bg-white/80 border border-[#d5dfeb] rounded-md shadow-inner focus:outline-none focus:ring-2 focus:ring-slate-400 placeholder:text-slate-500 placeholder:font-mono transition-shadow"
          />
        </div>

        {/* Upload Button */}
        <button
          onClick={() => alert('Upload clicked!')}
          className="flex items-center gap-2 px-4 py-1.5 bg-[#0f172a] hover:bg-[#1e293b] text-white text-sm font-bold rounded-md transition-all shadow-md shadow-slate-900/20 active:scale-95"
        >
          <svg
            className="w-4 h-4 text-white"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth="2"
              d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"
            />
          </svg>
          Upload
        </button>
      </div>
    </header>
  );
}