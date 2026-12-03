import React from "react";
import { BookOpen } from "lucide-react";

const escapeHtml = (str) =>
  str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");

const formatInlineBold = (text) => {
  const escaped = escapeHtml(text);
  return escaped.replace(
    /\*\*(.*?)\*\*/g,
    "<strong class='font-bold text-stone-900 dark:text-white'>$1</strong>"
  );
};

export function ChatMessageMarkdown({ text, compact = false }) {
  if (!text) return null;

  const lines = text.split("\n");
  const textSize = compact ? "text-xs" : "text-sm";
  const headingSize = compact ? "text-xs mt-2.5 mb-1" : "text-sm mt-3 mb-1.5";

  return (
    <div className="space-y-1">
      {lines.map((rawLine, idx) => {
        const line = rawLine.trim();
        if (!line) return null;

        if (line.startsWith("## ") || line.startsWith("### ")) {
          const headingText = line.replace(/^#{2,3}\s+/, "");
          return (
            <h4
              key={idx}
              className={`${headingSize} font-bold text-primary dark:text-accent font-serif`}
              dangerouslySetInnerHTML={{ __html: formatInlineBold(headingText) }}
            />
          );
        }

        if (line.startsWith("- ") || line.startsWith("• ") || line.startsWith("* ")) {
          const itemText = line.replace(/^[-•*]\s+/, "");
          return (
            <li
              key={idx}
              className={`list-disc list-inside ${textSize} text-stone-700 dark:text-stone-300 ml-2 my-0.5 leading-relaxed`}
            >
              <span dangerouslySetInnerHTML={{ __html: formatInlineBold(itemText) }} />
            </li>
          );
        }

        return (
          <p
            key={idx}
            dangerouslySetInnerHTML={{ __html: formatInlineBold(line) }}
            className={`${textSize} my-1 leading-relaxed text-stone-700 dark:text-stone-300`}
          />
        );
      })}
    </div>
  );
}

export function CitationPills({ citations = [], lang = "en", compact = false }) {
  if (!citations || citations.length === 0) return null;

  return (
    <div className={`flex flex-wrap gap-1.5 ${compact ? "pl-1" : "pl-2"}`}>
      {citations.map((cit, idx) => (
        <span
          key={`${cit.section_number}-${idx}`}
          title={cit.legal_category || "Nepal Lands Act, 2021 (1964)"}
          className={`inline-flex items-center space-x-1.5 px-2.5 py-1 bg-primary/5 dark:bg-primary/15 ${
            compact ? "text-[10px]" : "text-[11px]"
          } font-semibold rounded-full text-primary dark:text-accent border border-primary/20 dark:border-accent/25 shadow-sm`}
        >
          <BookOpen className={compact ? "h-3 w-3 flex-shrink-0" : "h-3.5 w-3.5 flex-shrink-0"} />
          <span>
            {lang === "en"
              ? `Section ${cit.section_number}: ${cit.title}`
              : `दफा ${cit.section_number}: ${cit.title}`}
          </span>
        </span>
      ))}
    </div>
  );
}
