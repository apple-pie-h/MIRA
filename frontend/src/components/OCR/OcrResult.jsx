import React, { useState } from "react";
import { Clipboard, Check, ChevronDown, ChevronUp, FileText, Download } from "lucide-react";

export default function OcrResult({ text }) {
  const [copied, setCopied] = useState(false);
  const [collapsed, setCollapsed] = useState(true);

  if (!text) return null;

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error("Failed to copy text", err);
    }
  };

  const handleDownload = () => {
    try {
      const element = document.createElement("a");
      const file = new Blob([text], { type: "text/plain;charset=utf-8" });
      element.href = URL.createObjectURL(file);
      element.download = "extracted_ocr_text.txt";
      document.body.appendChild(element);
      element.click();
      document.body.removeChild(element);
    } catch (err) {
      console.error("Failed to download text file", err);
    }
  };

  return (
    <div className="bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark card-rounded shadow-sm overflow-hidden transition-colors duration-300">
      {/* Header */}
      <div className="px-6 py-4 bg-stone-50/50 dark:bg-stone-800/20 border-b border-stone-100 dark:border-border-dark flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-primary/10 text-primary rounded-xl">
            <FileText className="h-5 w-5" />
          </div>
          <div>
            <h3 className="font-bold text-stone-900 dark:text-white font-serif">View Extracted Text</h3>
            <p className="text-xs text-stone-500 dark:text-stone-400">Raw content from scan</p>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={handleCopy}
            className="p-2 hover:bg-stone-100 dark:hover:bg-stone-800 text-stone-500 dark:text-stone-400 rounded-xl transition-colors"
            title="Copy text"
          >
            {copied ? <Check className="h-4 w-4 text-green-600" /> : <Clipboard className="h-4 w-4" />}
          </button>
          <button
            onClick={handleDownload}
            className="p-2 hover:bg-stone-100 dark:hover:bg-stone-800 text-stone-500 dark:text-stone-400 rounded-xl transition-colors"
            title="Download text file"
          >
            <Download className="h-4 w-4" />
          </button>
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="p-2 hover:bg-stone-100 dark:hover:bg-stone-800 text-stone-500 dark:text-stone-400 rounded-xl transition-colors"
          >
            {collapsed ? <ChevronDown className="h-4 w-4" /> : <ChevronUp className="h-4 w-4" />}
          </button>
        </div>
      </div>

      {/* Content Text Block */}
      {!collapsed && (
        <div className="p-6">
          <div className="bg-stone-50 dark:bg-stone-800/40 p-4 border border-stone-200/30 dark:border-border-dark rounded-2xl max-h-[300px] overflow-y-auto">
            <pre className="text-xs font-mono text-stone-750 dark:text-stone-300 whitespace-pre-wrap leading-relaxed">
              {text}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
