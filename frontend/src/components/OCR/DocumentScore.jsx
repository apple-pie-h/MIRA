import React from "react";
import { CheckCircle2, AlertTriangle, XCircle, Shield, Award, HelpCircle } from "lucide-react";

export default function DocumentScore({ score, checks }) {
  if (score === null || !checks || checks.length === 0) return null;

  // Choose color theme based on score value
  const getScoreColorClass = (val) => {
    if (val >= 80) return "text-green-600 dark:text-green-400";
    if (val >= 50) return "text-amber-500 dark:text-amber-400";
    return "text-red-500 dark:text-red-400";
  };

  const getScoreBgClass = (val) => {
    if (val >= 80) return "bg-green-500/10 text-green-700 dark:text-green-400 border-green-200/40";
    if (val >= 50) return "bg-amber-500/10 text-amber-700 dark:text-amber-400 border-amber-200/40";
    return "bg-red-500/10 text-red-700 dark:text-red-400 border-red-200/40";
  };

  // SVG Radial Gauge Configs
  const radius = 50;
  const strokeWidth = 8;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (score / 100) * circumference;

  return (
    <div className="bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark card-rounded p-6 shadow-sm space-y-6 transition-all duration-300 hover:shadow-md">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="flex items-start space-x-3">
          <div className="p-2 bg-primary/10 text-primary rounded-xl mt-0.5">
            <Shield className="h-5 w-5" />
          </div>
          <div>
            <h3 className="font-bold text-stone-900 dark:text-white font-serif">Document Integrity & Clarity</h3>
            <p className="text-xs text-stone-500 dark:text-stone-400 mt-0.5">
              AI analysis of critical data fields required for legal validation.
            </p>
          </div>
        </div>

        <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${getScoreBgClass(score)}`}>
          AI Audited
        </span>
      </div>

      {/* Main Score Layout */}
      <div className="flex flex-col md:flex-row items-center gap-8 py-2">
        {/* Radial Gauge */}
        <div className="relative flex items-center justify-center flex-shrink-0">
          <svg className="w-32 h-32 transform -rotate-90">
            {/* Background Circle */}
            <circle
              cx="64"
              cy="64"
              r={radius}
              className="stroke-stone-100 dark:stroke-stroke-dark"
              strokeWidth={strokeWidth}
              fill="transparent"
            />
            {/* Animated Score Progress Circle */}
            <circle
              cx="64"
              cy="64"
              r={radius}
              className={`transition-all duration-1000 ease-out ${
                score >= 80 ? "stroke-green-500" : score >= 50 ? "stroke-amber-500" : "stroke-red-500"
              }`}
              strokeWidth={strokeWidth}
              fill="transparent"
              strokeDasharray={circumference}
              strokeDashoffset={strokeDashoffset}
              strokeLinecap="round"
            />
          </svg>
          {/* Inner Percentage text */}
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className={`text-3xl font-extrabold font-serif ${getScoreColorClass(score)}`}>
              {score}%
            </span>
            <span className="text-[10px] text-stone-400 dark:text-stone-500 uppercase tracking-wider font-semibold">
              Clarity Score
            </span>
          </div>
        </div>

        {/* Narrative / Context summary */}
        <div className="flex-grow space-y-2 text-center md:text-left">
          <h4 className="font-bold text-sm text-stone-800 dark:text-white flex items-center justify-center md:justify-start gap-1.5">
            <Award className="h-4 w-4 text-primary" />
            {score >= 80 ? "High Quality Document" : score >= 50 ? "Moderate Completeness" : "Requires Attention"}
          </h4>
          <p className="text-xs text-stone-600 dark:text-stone-400 leading-relaxed max-w-md">
            {score >= 80
              ? "All core legal variables (Kitta plot, landowner registry metadata, and measurements) were clearly identified in the OCR text. Very low risk of extraction failure."
              : score >= 50
              ? "Some metadata points are partially missing or obscured in the scanned image. We recommend cross-verifying missing ward numbers or owner citizenship stamps."
              : "Critical metadata fields are missing or low-confidence. Please ensure the scan is high contrast, free of blur, and captures all official Land Reform seals."}
          </p>
        </div>
      </div>

      <hr className="border-stone-100 dark:border-border-dark" />

      {/* Grid of Checked Parameters */}
      <div className="space-y-3">
        <h4 className="font-bold text-xs uppercase tracking-wider text-stone-400 dark:text-stone-500">
          Deed Elements Audit Breakdown
        </h4>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
          {checks.map((item) => {
            const isClear = item.status === "Clear";
            const isWarn = item.status === "Needs Review";
            const isMissing = item.status === "Missing";

            return (
              <div
                key={item.key}
                className="p-3.5 border border-stone-200/50 dark:border-border-dark/60 rounded-2xl bg-stone-50/20 dark:bg-stone-850/5 hover:border-stone-300 dark:hover:border-stone-700 transition-all duration-200 flex items-start space-x-3.5"
              >
                {/* Status Indicator Icon */}
                <div className="flex-shrink-0 mt-0.5">
                  {isClear && <CheckCircle2 className="h-5 w-5 text-green-600" />}
                  {isWarn && <AlertTriangle className="h-5 w-5 text-amber-500" />}
                  {isMissing && <XCircle className="h-5 w-5 text-red-500" />}
                </div>

                {/* Checked parameter details */}
                <div className="space-y-0.5">
                  <div className="flex items-center space-x-1.5 flex-wrap gap-1">
                    <span className="font-bold text-xs text-stone-900 dark:text-white">
                      {item.label}
                    </span>
                    <span
                      className={`text-[9px] px-2 py-0.5 rounded-full font-bold uppercase ${
                        isClear
                          ? "bg-green-100 dark:bg-green-950/40 text-green-700 dark:text-green-400"
                          : isWarn
                          ? "bg-amber-100 dark:bg-amber-950/40 text-amber-700 dark:text-amber-400"
                          : "bg-red-100 dark:bg-red-950/40 text-red-700 dark:text-red-400"
                      }`}
                    >
                      {item.status}
                    </span>
                  </div>
                  <p className="text-[10px] text-stone-400 dark:text-stone-500">
                    {item.description}
                  </p>
                  <p className="text-[11px] text-stone-600 dark:text-stone-400 italic pt-1 leading-relaxed">
                    {item.detail}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
