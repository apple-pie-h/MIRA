import React from "react";
import { Sparkles, ShieldAlert, ArrowRightCircle, ListChecks } from "lucide-react";

export default function SummaryBox({ text }) {
  if (!text) return null;

  // Function to extract parsed headers dynamically or format structured highlights
  const parseSummarySection = () => {
    // Basic heuristics to split sections if they contain markers like Clauses, Risks, or Steps
    const lines = text.split("\n");
    let importantClauses = [];
    let risks = [];
    let steps = [];
    let mainExplanation = [];

    let currentSection = "main";

    lines.forEach((line) => {
      const lower = line.toLowerCase();
      if (lower.includes("clause") || lower.includes("key point") || lower.includes("provision")) {
        currentSection = "clauses";
      } else if (lower.includes("risk") || lower.includes("warning") || lower.includes("prohibition")) {
        currentSection = "risks";
      } else if (lower.includes("step") || lower.includes("recommend") || lower.includes("guidance")) {
        currentSection = "steps";
      } else if (line.trim()) {
        if (currentSection === "main") mainExplanation.push(line);
        else if (currentSection === "clauses") importantClauses.push(line);
        else if (currentSection === "risks") risks.push(line);
        else if (currentSection === "steps") steps.push(line);
      }
    });

    // Fallback if formatting was unstructured
    if (importantClauses.length === 0 && risks.length === 0 && steps.length === 0) {
      // Split by paragraphs
      const paragraphs = text.split("\n\n");
      mainExplanation = [paragraphs[0] || ""];
      importantClauses = paragraphs.slice(1, 3);
      risks = paragraphs.slice(3, 4);
      steps = paragraphs.slice(4);
    }

    return { mainExplanation, importantClauses, risks, steps };
  };

  const { mainExplanation, importantClauses, risks, steps } = parseSummarySection();

  return (
    <div className="bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark card-rounded p-6 shadow-sm space-y-6 transition-colors duration-300">
      {/* Header */}
      <div className="flex items-center space-x-3">
        <div className="p-2 bg-accent/10 text-accent rounded-xl">
          <Sparkles className="h-5 w-5" />
        </div>
        <div>
          <h3 className="font-bold text-stone-900 dark:text-white font-serif">AI Legal Summary</h3>
          <p className="text-xs text-stone-500 dark:text-stone-400">Simplified document explanation</p>
        </div>
      </div>

      {/* Main explanation paragraph */}
      <div className="text-stone-700 dark:text-stone-300 text-base leading-relaxed font-sans border-l-4 border-primary pl-4">
        {mainExplanation.map((p, idx) => (
          <p key={idx} className="mb-2">{p.replace(/[-*#]/g, "").trim()}</p>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-2">
        {/* Important Clauses */}
        <div className="bg-stone-50 dark:bg-stone-800/40 p-5 rounded-2xl border border-stone-100 dark:border-border-dark space-y-3">
          <div className="flex items-center space-x-2 text-primary">
            <ListChecks className="h-5 w-5 flex-shrink-0" />
            <h4 className="font-bold text-sm text-stone-900 dark:text-white">Important Clauses</h4>
          </div>
          <ul className="space-y-2 text-xs text-stone-600 dark:text-stone-400 leading-relaxed list-disc pl-4">
            {importantClauses.map((item, idx) => (
              <li key={idx}>{item.replace(/[-*#]/g, "").trim()}</li>
            ))}
            {importantClauses.length === 0 && <li>No specific clauses flagged.</li>}
          </ul>
        </div>

        {/* Key Risks */}
        <div className="bg-red-50/50 dark:bg-red-950/10 p-5 rounded-2xl border border-red-100/50 dark:border-red-900/10 space-y-3">
          <div className="flex items-center space-x-2 text-red-600 dark:text-red-400">
            <ShieldAlert className="h-5 w-5 flex-shrink-0" />
            <h4 className="font-bold text-sm text-stone-900 dark:text-white">Flagged Risks</h4>
          </div>
          <ul className="space-y-2 text-xs text-stone-600 dark:text-stone-400 leading-relaxed list-disc pl-4">
            {risks.map((item, idx) => (
              <li key={idx} className="text-red-900/90 dark:text-red-400/90">
                {item.replace(/[-*#]/g, "").trim()}
              </li>
            ))}
            {risks.length === 0 && <li className="text-stone-500">No high-risk clauses detected.</li>}
          </ul>
        </div>

        {/* Recommended Steps */}
        <div className="bg-stone-50 dark:bg-stone-800/40 p-5 rounded-2xl border border-stone-100 dark:border-border-dark space-y-3">
          <div className="flex items-center space-x-2 text-accent">
            <ArrowRightCircle className="h-5 w-5 flex-shrink-0" />
            <h4 className="font-bold text-sm text-stone-900 dark:text-white">Recommended Steps</h4>
          </div>
          <ul className="space-y-2 text-xs text-stone-600 dark:text-stone-400 leading-relaxed list-disc pl-4">
            {steps.map((item, idx) => (
              <li key={idx}>{item.replace(/[-*#]/g, "").trim()}</li>
            ))}
            {steps.length === 0 && <li>Follow up with a legal advisor to inspect your title.</li>}
          </ul>
        </div>
      </div>
    </div>
  );
}
