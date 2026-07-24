import React from "react";

export default function Logo({ className = "h-8 w-8" }) {
  return (
    <svg
      viewBox="0 0 100 100"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
    >
      {/* Mountain outline representing Nepal's topography */}
      <path
        d="M20 50L40 25L60 45L80 20L95 45"
        stroke="#C7A76C"
        strokeWidth="4.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        className="text-accent stroke-current"
      />
      
      {/* Rolling agricultural terrace lines (Bhumi) representing farming land */}
      <path
        d="M10 75C30 70 70 70 90 75"
        stroke="#355E3B"
        strokeWidth="5"
        strokeLinecap="round"
        className="text-primary stroke-current"
      />
      <path
        d="M15 85C35 80 65 80 85 85"
        stroke="#355E3B"
        strokeWidth="4.5"
        strokeLinecap="round"
        className="text-primary stroke-current"
      />

      {/* Setu (Bridge) arch connecting pathways */}
      <path
        d="M15 65C35 48 65 48 85 65"
        stroke="#355E3B"
        strokeWidth="6"
        strokeLinecap="round"
        className="text-primary stroke-current"
      />
      
      {/* Bridge supports */}
      <line x1="30" y1="58" x2="30" y2="72" stroke="#355E3B" strokeWidth="3" className="text-primary stroke-current" />
      <line x1="50" y1="53" x2="50" y2="71" stroke="#355E3B" strokeWidth="3" className="text-primary stroke-current" />
      <line x1="70" y1="58" x2="70" y2="72" stroke="#355E3B" strokeWidth="3" className="text-primary stroke-current" />

      {/* Balance scale of Justice representing Legal Guidance */}
      <circle cx="50" cy="35" r="3" fill="#C7A76C" className="text-accent fill-current" />
      <line x1="50" y1="35" x2="50" y2="52" stroke="#C7A76C" strokeWidth="3.2" className="text-accent stroke-current" />
      <line x1="38" y1="42" x2="62" y2="42" stroke="#C7A76C" strokeWidth="4.5" strokeLinecap="round" className="text-accent stroke-current" />
      
      {/* Left scale pan */}
      <line x1="38" y1="42" x2="34" y2="50" stroke="#C7A76C" strokeWidth="1.6" className="text-accent stroke-current" />
      <line x1="38" y1="42" x2="42" y2="50" stroke="#C7A76C" strokeWidth="1.6" className="text-accent stroke-current" />
      <path d="M32 50H44" stroke="#C7A76C" strokeWidth="3.5" strokeLinecap="round" className="text-accent stroke-current" />
      
      {/* Right scale pan */}
      <line x1="62" y1="42" x2="58" y2="50" stroke="#C7A76C" strokeWidth="1.6" className="text-accent stroke-current" />
      <line x1="62" y1="42" x2="66" y2="50" stroke="#C7A76C" strokeWidth="1.6" className="text-accent stroke-current" />
      <path d="M56 50H68" stroke="#C7A76C" strokeWidth="3.5" strokeLinecap="round" className="text-accent stroke-current" />
    </svg>
  );
}
