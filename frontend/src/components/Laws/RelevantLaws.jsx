import React, { useState } from "react";
import { FileSearch, ChevronDown, ChevronUp, BookOpen, Scale, HelpCircle } from "lucide-react";

export default function RelevantLaws({ sections }) {
  const [expandedId, setExpandedId] = useState(null);

  if (!sections || sections.length === 0) return null;

  const toggleExpand = (id) => {
    setExpandedId(expandedId === id ? null : id);
  };

  return (
    <div className="bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark card-rounded p-6 shadow-sm space-y-4 transition-colors duration-300">
      {/* Header */}
      <div className="flex items-start space-x-3.5">
        <div className="p-2.5 bg-primary/10 text-primary rounded-xl flex-shrink-0 mt-0.5">
          <FileSearch className="h-5.5 w-5.5" />
        </div>
        <div>
          <h3 className="font-bold text-stone-900 dark:text-white font-serif text-sm sm:text-base">
            Grounding Legal References
          </h3>
          <p className="text-xs text-stone-600 dark:text-stone-450 mt-1.5 leading-relaxed">
            <strong>Why were these retrieved?</strong> The legal references listed below are the official statutory sections retrieved from Nepal's land legislation that the AI analyzed and referenced to support its plain-language answer, ensuring your response is grounded in actual law.
          </p>
        </div>
      </div>

      {/* Grid of Sections */}
      <div className="grid grid-cols-1 gap-4 pt-2">
        {sections.map((sec, idx) => {
          const uniqueId = sec.id || `section-${idx}`;
          const isExpanded = expandedId === uniqueId;
          
          // Get short summary snippet
          const textExcerpt = sec.plain_summary || sec.summary || sec.original_text || "";
          const briefSummary = textExcerpt.length > 120 ? `${textExcerpt.slice(0, 120)}...` : textExcerpt;

          return (
            <div
              key={uniqueId}
              className="border border-stone-200/50 dark:border-border-dark rounded-2xl overflow-hidden hover:shadow-sm transition-all duration-200 bg-stone-50/30 dark:bg-stone-850/10"
            >
              {/* Expand Toggle Trigger */}
              <div
                onClick={() => toggleExpand(uniqueId)}
                className="p-5 flex items-center justify-between cursor-pointer select-none gap-4"
              >
                <div className="flex items-start space-x-4">
                  <div className="px-3 py-1.5 bg-primary/10 dark:bg-primary/20 text-primary font-extrabold text-xs rounded-full flex-shrink-0">
                    Sec {sec.section_number}
                  </div>
                  <div>
                    <h4 className="font-bold text-sm text-stone-900 dark:text-white font-serif">{sec.title}</h4>
                    <p className="text-xs text-stone-500 dark:text-stone-400 font-medium my-0.5">
                      {sec.legal_category || "General Land Act Section"}
                    </p>
                    
                    {/* Excerpt */}
                    {!isExpanded && (
                      <p className="text-xs text-stone-600 dark:text-stone-450 leading-relaxed mt-1">
                        {briefSummary}
                      </p>
                    )}
                  </div>
                </div>
                
                <div className="flex items-center space-x-3 text-stone-400 flex-shrink-0">
                  <span className="text-[10px] font-mono hidden sm:inline">Score: {sec.score ? sec.score.toFixed(2) : "0.85"}</span>
                  {isExpanded ? <ChevronUp className="h-4 w-4 text-primary" /> : <ChevronDown className="h-4 w-4" />}
                </div>
              </div>

              {/* Collapsed/Expanded details content */}
              {isExpanded && (
                <div className="px-5 pb-5 pt-3 border-t border-stone-100 dark:border-border-dark space-y-4 bg-white dark:bg-stone-800/30">
                  <div className="space-y-1">
                    <span className="text-[10px] font-bold text-stone-400 uppercase tracking-wider">PLAIN EXPLANATION</span>
                    <p className="text-xs text-stone-600 dark:text-stone-300 leading-relaxed">
                      {sec.plain_summary || sec.summary || "Summary details are available in the raw citation text."}
                    </p>
                  </div>

                  <div className="space-y-1">
                    <span className="text-[10px] font-bold text-stone-400 uppercase tracking-wider">ORIGINAL LEGISLATIVE TEXT</span>
                    <pre className="p-3 bg-stone-50 dark:bg-stone-900 text-xs font-mono text-stone-700 dark:text-stone-300 whitespace-pre-wrap rounded-xl border border-stone-100 dark:border-border-dark leading-relaxed max-h-[200px] overflow-y-auto">
                      {sec.original_text}
                    </pre>
                  </div>

                  <div className="flex items-center space-x-1.5 text-stone-400 text-[10px]">
                    <Scale className="h-3 w-3" />
                    <span>Citations: {sec.citations ? sec.citations.join(", ") : `Section ${sec.section_number}`}</span>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
