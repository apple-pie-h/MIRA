import React from "react";
import { History, FileText, CheckCircle2, AlertCircle } from "lucide-react";

export default function RecentDocuments({ list, onSelect }) {
  return (
    <div className="bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark card-rounded p-6 shadow-sm space-y-4 transition-colors duration-300">
      <div className="flex items-center space-x-3">
        <div className="p-2 bg-primary/10 text-primary rounded-xl">
          <History className="h-5 w-5" />
        </div>
        <div>
          <h3 className="font-bold text-stone-900 dark:text-white font-serif">Recent Documents</h3>
          <p className="text-xs text-stone-500 dark:text-stone-400 font-medium">History of uploads</p>
        </div>
      </div>

      <div className="space-y-3">
        {list.map((doc, idx) => (
          <div
            key={idx}
            onClick={() => onSelect(doc)}
            className="flex items-center justify-between p-4 border border-stone-100 dark:border-border-dark hover:border-primary/25 rounded-2xl cursor-pointer bg-stone-50/20 dark:bg-stone-800/5 hover:bg-stone-50 dark:hover:bg-stone-800/10 transition-all duration-200"
          >
            <div className="flex items-center space-x-3">
              <div className="p-2.5 bg-stone-100 dark:bg-stone-800 rounded-xl text-stone-500">
                <FileText className="h-5 w-5" />
              </div>
              <div>
                <h4 className="font-bold text-xs text-stone-800 dark:text-white truncate max-w-[150px] sm:max-w-xs">
                  {doc.filename}
                </h4>
                <p className="text-[10px] text-stone-400">{doc.date || "Just now"}</p>
              </div>
            </div>

            <div className="flex items-center space-x-2">
              {doc.clarity_score !== undefined && doc.clarity_score !== null && (
                <span className={`inline-flex items-center px-2 py-0.5 text-[10px] font-bold rounded-full border ${
                  doc.clarity_score >= 80 
                    ? "bg-green-50 dark:bg-green-950/20 text-green-700 dark:text-green-400 border-green-250" 
                    : doc.clarity_score >= 50
                    ? "bg-amber-50 dark:bg-amber-950/20 text-amber-700 dark:text-amber-400 border-amber-250"
                    : "bg-red-50 dark:bg-red-950/20 text-red-700 dark:text-red-400 border-red-250"
                }`}>
                  Score: {doc.clarity_score}%
                </span>
              )}
              <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 bg-green-50 dark:bg-green-950/20 text-[10px] font-semibold text-green-700 dark:text-green-400 rounded-full border border-green-200">
                <CheckCircle2 className="h-3 w-3" />
                <span>OCR Extracted</span>
              </span>
            </div>
          </div>
        ))}

        {list.length === 0 && (
          <div className="py-8 text-center text-xs text-stone-400">
            No documents uploaded yet.
          </div>
        )}
      </div>
    </div>
  );
}
