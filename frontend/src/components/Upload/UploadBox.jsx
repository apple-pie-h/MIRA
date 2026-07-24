import React, { useState, useRef } from "react";
import { Upload, FileText, CheckCircle2, AlertCircle, Loader2 } from "lucide-react";
import { uploadDocument } from "../../services/api";

export default function UploadBox({ onUploadSuccess, lang = "en" }) {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState(null); // 'success' | 'error'
  const [errorMessage, setErrorMessage] = useState("");
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const processFile = async (file) => {
    if (!file) return;
    
    // Check file type
    const validTypes = ["application/pdf", "image/png", "image/jpeg", "image/jpg"];
    if (!validTypes.includes(file.type)) {
      setStatus("error");
      setErrorMessage(
        lang === "en" 
          ? "Invalid file format. Please upload PDF, PNG, or JPG." 
          : "अवैध कागजात ढाँचा। कृपया पिडिएफ (PDF), पिएनजी (PNG), वा जेपिजी (JPG) अपलोड गर्नुहोस्।"
      );
      return;
    }

    setUploading(true);
    setProgress(15);
    setStatus(null);

    // Simulate upload progress
    const interval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 80) {
          clearInterval(interval);
          return 80;
        }
        return prev + 15;
      });
    }, 200);

    try {
      const res = await uploadDocument(file);
      clearInterval(interval);
      setProgress(100);
      setStatus("success");
      
      if (onUploadSuccess) {
        onUploadSuccess({
          filename: file.name,
          extracted_text: res.extracted_text,
          ai_explanation: res.summary || res.ai_explanation || "",
          citations: (res.detected_sections || []).map(sec => ({
            section_number: sec,
            title: lang === "en" ? `Section ${sec} of the Lands Act` : `भूमि ऐनको दफा ${sec}`
          })),
          context_used: [],
          debug_info: null,
          clarity_score: res.clarity_score || 0,
          integrity_checks: res.integrity_checks || []
        });
      }
    } catch (err) {
      clearInterval(interval);
      setStatus("error");
      setErrorMessage(
        err.response?.data?.detail || 
        (lang === "en" 
          ? "OCR processing failed. Please check files and try again." 
          : "ओसीआर प्रशोधन असफल भयो। कृपया फाइलहरू जाँच गरी पुन: प्रयास गर्नुहोस्।")
      );
    } finally {
      setUploading(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      processFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      processFile(e.target.files[0]);
    }
  };

  return (
    <div className="bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark card-rounded p-6 shadow-sm transition-colors duration-300">
      <h3 className="text-lg font-bold text-stone-900 dark:text-white font-serif mb-4 flex items-center space-x-2">
        <Upload className="h-5 w-5 text-primary" />
        <span>{lang === "en" ? "Document OCR & Summarizer" : "कागजात ओसीआर र सारांशक"}</span>
      </h3>

      <div
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`border-2 border-dashed rounded-[20px] p-8 text-center cursor-pointer transition-all duration-200 flex flex-col items-center justify-center space-y-4 ${
          dragActive
            ? "border-primary bg-primary/5"
            : "border-stone-200 dark:border-border-dark hover:border-primary/50"
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          className="hidden"
          accept=".pdf,.png,.jpg,.jpeg"
          onChange={handleChange}
        />

        <div className="p-4 bg-primary/10 text-primary rounded-full">
          <Upload className="h-7 w-7" />
        </div>

        <div>
          <p className="font-semibold text-stone-800 dark:text-white text-sm">
            {lang === "en" ? (
              <>Drag & drop land document here, or <span className="text-primary hover:underline">browse</span></>
            ) : (
              <>यहाँ जग्गाको कागजात तान्नुहोस् र छोड्नुहोस्, वा <span className="text-primary hover:underline">ब्राउज</span> गर्नुहोस्</>
            )}
          </p>
          <p className="text-xs text-stone-400 dark:text-stone-500 mt-1">
            {lang === "en" ? "Supports PDF, PNG, JPG up to 10MB" : "पिडिएफ (PDF), पिएनजी (PNG), जेपिजी (JPG) १० एमबी सम्म समर्थित छ"}
          </p>
        </div>
      </div>

      {/* Progress & Uploading State */}
      {uploading && (
        <div className="mt-4 p-4 bg-stone-50 dark:bg-stone-800/40 border border-stone-100 dark:border-border-dark rounded-[16px] space-y-2">
          <div className="flex items-center justify-between text-xs">
            <div className="flex items-center space-x-2 text-stone-600 dark:text-stone-400">
              <Loader2 className="h-4 w-4 animate-spin text-primary" />
              <span>{lang === "en" ? "Analyzing document and running OCR..." : "कागजात विश्लेषण र ओसीआर चल्दैछ..."}</span>
            </div>
            <span className="font-bold text-primary">{progress}%</span>
          </div>
          <div className="w-full bg-stone-200 dark:bg-stone-800 h-2 rounded-full overflow-hidden">
            <div className="bg-primary h-full transition-all duration-200" style={{ width: `${progress}%` }}></div>
          </div>
        </div>
      )}

      {/* Status Blocks */}
      {status === "success" && (
        <div className="mt-4 p-4 bg-green-50 dark:bg-green-950/20 border border-green-200/40 dark:border-green-900/30 text-green-800 dark:text-green-400 rounded-[16px] flex items-start space-x-3 text-sm">
          <CheckCircle2 className="h-5 w-5 text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-bold">{lang === "en" ? "OCR extraction complete!" : "ओसीआर निकासी पूरा भयो!"}</p>
            <p className="text-xs text-green-700/80 dark:text-green-500/80">
              {lang === "en" 
                ? "Extracted legal sections have been processed and simplified successfully." 
                : "निकासी गरिएका कानूनी खण्डहरू सफलतापूर्वक प्रशोधन र सरलीकरण गरिएका छन्।"}
            </p>
          </div>
        </div>
      )}

      {/* Error Block */}
      {status === "error" && (
        <div className="mt-4 p-4 bg-red-50 dark:bg-red-950/20 border border-red-200/40 dark:border-red-900/30 text-red-800 dark:text-red-400 rounded-[16px] flex items-start space-x-3 text-sm">
          <AlertCircle className="h-5 w-5 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-bold">{lang === "en" ? "Processing Error" : "प्रशोधन त्रुटि"}</p>
            <p className="text-xs text-red-700/80 dark:text-red-500/80">{errorMessage}</p>
          </div>
        </div>
      )}
    </div>
  );
}
