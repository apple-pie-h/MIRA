import React from "react";
import { Check, ShieldCheck, Scale, FileText, Sparkles, Building, Briefcase } from "lucide-react";
import { translations } from "../../utils/translations";

export default function PricingPlans({ lang = "en" }) {
  const t = translations[lang] || translations.en;

  const advisorPlans = [
    {
      name: lang === "en" ? "Basic Verified" : "आधारभूत प्रमाणित",
      price: lang === "en" ? "NPR 0" : "रु ०",
      period: lang === "en" ? "forever" : "सधैंभरि",
      desc: lang === "en" 
        ? "Perfect for legal professionals starting out on the MIRA directory."
        : "महिरा निर्देशिकामा नयाँ प्रवेश गर्ने कानूनी पेशेवरहरूको लागि उपयुक्त।",
      features: lang === "en" ? [
        "Basic verified listing on directory",
        "Standard search placement",
        "Public contact details display",
        "Email message notifications",
      ] : [
        "निर्देशिकामा आधारभूत प्रमाणित सूचीकरण",
        "मानक खोज स्थान (खोज परिणाममा मध्यम)",
        "सार्वजनिक सम्पर्क विवरण प्रदर्शन",
        "इमेल सन्देश सूचनाहरू",
      ],
      commission: lang === "en" ? "10% commission per successful booking" : "सफल बुकिङ प्रति १०% कमिसन शुल्क",
      highlight: false,
      badge: lang === "en" ? "Free" : "नि:शुल्क"
    },
    {
      name: lang === "en" ? "Featured Partner" : "विशेष साझेदार",
      price: lang === "en" ? "NPR 2,500" : "रु २,५००",
      period: lang === "en" ? "monthly" : "प्रति महिना",
      desc: lang === "en"
        ? "Designed for active advocates looking to grow their client base."
        : "आफ्नो ग्राहक वर्ग विस्तार गर्न चाहने सक्रिय अधिवक्ताहरूका लागि डिजाइन गरिएको।",
      features: lang === "en" ? [
        "Increased directory visibility (top search results)",
        "Premium 'Featured Partner' badge status",
        "Advanced client insights & profile analytics",
        "Enhanced profile (photos, specializations, office hours)",
        "Priority bookings & customer support",
      ] : [
        "बढ्दो निर्देशिका दृश्यता (खोज परिणामको शीर्ष स्थान)",
        "प्रिमियम 'विशेष साझेदार' ब्याज स्थिति",
        "उन्नत ग्राहक अन्तर्दृष्टि र प्रोफाइल विश्लेषण",
        "परिष्कृत प्रोफाइल (फोटो, विशेषज्ञता, कार्यालय समय)",
        "प्राथमिकता बुकिङ र ग्राहक समर्थन",
      ],
      commission: lang === "en" ? "10% commission per successful booking" : "सफल बुकिङ प्रति १०% कमिसन शुल्क",
      highlight: true,
      badge: lang === "en" ? "Popular" : "लोकप्रिय"
    }
  ];

  const docServices = [
    {
      title: lang === "en" ? "Basic Legal Forms" : "आधारभूत कानूनी फारमहरू",
      price: lang === "en" ? "NPR 100 – 300" : "रु १०० - ३००",
      desc: lang === "en"
        ? "Standardized templates for simple notifications, declarations, and administrative templates."
        : "साधारण सूचना, घोषणा, र प्रशासनिक कागजातका लागि मानकीकृत फारमहरू।",
      icon: FileText,
      color: "bg-primary/10 text-primary"
    },
    {
      title: lang === "en" ? "Customized Agreements" : "अनुकूलित सम्झौताहरू",
      price: lang === "en" ? "NPR 300 – 700" : "रु ३०० - ७००",
      desc: lang === "en"
        ? "Tailored contract templates, land leases, tenancy deeds, coparcener partition outlines, and custom clauses."
        : "अनुकूलित सम्झौता टेम्प्लेटहरू, जग्गा भाडा, बहाल लिखत, अंशबन्डा रूपरेखा, र अनुकूलित बुँदाहरू।",
      icon: Scale,
      color: "bg-accent/10 text-accent"
    },
    {
      title: lang === "en" ? "Premium Editable Documents" : "प्रिमियम सम्पादन योग्य कागजातहरू",
      price: lang === "en" ? "NPR 500 – 1,000" : "रु ५०० - १,०००",
      desc: lang === "en"
        ? "Fully comprehensive, premium editable documents in MS Word (.docx) and PDF formats with detailed compliance comments."
        : "एमएस वर्ड (.docx) र पीडीएफ ढाँचामा विस्तृत अनुपालन टिप्पणीहरू सहितका पूर्ण प्रिमियम कागजातहरू।",
      icon: ShieldCheck,
      color: "bg-green-500/10 text-green-600 dark:text-green-400"
    }
  ];

  return (
    <div className="space-y-12 animate-fade-in font-sans">
      {/* Header */}
      <div className="text-center max-w-2xl mx-auto space-y-4">
        <div className="inline-flex items-center space-x-2 px-3 py-1 bg-primary/10 text-primary rounded-full text-xs font-bold uppercase tracking-wider">
          <Sparkles className="h-4 w-4" />
          <span>{lang === "en" ? "Plans & Service Pricing" : "योजना र सेवा मूल्य निर्धारण"}</span>
        </div>
        <h2 className="text-3xl font-extrabold font-serif text-stone-900 dark:text-white sm:text-4xl">
          {lang === "en" ? "Simple, Transparent Pricing" : "सरल र स्पष्ट मूल्य निर्धारण"}
        </h2>
        <p className="text-stone-500 dark:text-stone-400 text-sm sm:text-base">
          {lang === "en" 
            ? "MIRA connects legal professionals and citizens with clear, upfront subscription plans and document services."
            : "महिरा (MIRA) ले कानूनी पेशेवर र नागरिकहरूलाई स्पष्ट सदस्यता योजना र कागजात सेवाहरू मार्फत जोड्दछ।"}
        </p>
      </div>

      {/* Grid: Advisor Plans */}
      <div className="space-y-6">
        <div className="border-b border-stone-200/50 dark:border-border-dark pb-4 flex items-center space-x-3">
          <Briefcase className="h-5 w-5 text-primary" />
          <h3 className="text-xl font-bold font-serif text-stone-850 dark:text-white">{t.planHeader}</h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto pt-2">
          {advisorPlans.map((plan, idx) => (
            <div
              key={idx}
              className={`rounded-3xl p-8 border transition-all duration-300 relative flex flex-col justify-between ${
                plan.highlight
                  ? "bg-white dark:bg-card-dark border-primary shadow-lg shadow-primary/5 dark:shadow-none scale-105"
                  : "bg-white/60 dark:bg-card-dark/60 border-stone-200/60 dark:border-border-dark shadow-sm hover:shadow-md"
              }`}
            >
              {plan.highlight && (
                <span className="absolute -top-3.5 right-6 px-3 py-1 bg-primary text-white text-[10px] font-bold uppercase tracking-wider rounded-full shadow-sm">
                  {plan.badge}
                </span>
              )}
              
              <div className="space-y-6">
                <div>
                  <h4 className="text-xl font-extrabold font-serif text-stone-900 dark:text-white">{plan.name}</h4>
                  <p className="text-stone-500 dark:text-stone-400 text-xs mt-1.5 leading-relaxed">{plan.desc}</p>
                </div>

                <div className="flex items-baseline text-stone-900 dark:text-white">
                  <span className="text-3xl font-extrabold tracking-tight font-serif">{plan.price}</span>
                  <span className="ml-1 text-sm font-semibold text-stone-400">/{plan.period}</span>
                </div>

                <div className="border-t border-stone-100 dark:border-border-dark/40 pt-6">
                  <div className="text-[10px] font-bold text-stone-400 uppercase tracking-wider mb-3">{lang === "en" ? "What's Included:" : "के के समावेश छन्:"}</div>
                  <ul className="space-y-3.5">
                    {plan.features.map((feat, fIdx) => (
                      <li key={fIdx} className="flex items-start space-x-3 text-xs text-stone-600 dark:text-stone-300">
                        <Check className="h-4 w-4 text-primary flex-shrink-0 mt-0.5" />
                        <span>{feat}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="mt-8 pt-6 border-t border-stone-100 dark:border-border-dark/40 bg-stone-50/50 dark:bg-stone-850/15 -mx-8 -mb-8 p-6 rounded-b-3xl">
                <div className="text-[10px] font-bold text-amber-600 dark:text-amber-400 uppercase tracking-wider mb-1">{lang === "en" ? "TRANSPARENCY NOTICE" : "कमिसन पारदर्शिता सूचना"}</div>
                <div className="text-[11px] text-stone-500 dark:text-stone-400 leading-relaxed font-sans">
                  {plan.commission}.
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Grid: Document Services */}
      <div className="space-y-6 pt-6">
        <div className="border-b border-stone-200/50 dark:border-border-dark pb-4 flex items-center space-x-3">
          <FileText className="h-5 w-5 text-primary" />
          <h3 className="text-xl font-bold font-serif text-stone-850 dark:text-white">{t.documents}</h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 pt-2">
          {docServices.map((service, idx) => {
            const Icon = service.icon;
            return (
              <div
                key={idx}
                className="bg-white/60 dark:bg-card-dark/60 p-8 border border-stone-200/60 dark:border-border-dark rounded-3xl shadow-sm hover:shadow-md transition-all duration-300 flex flex-col justify-between"
              >
                <div className="space-y-6">
                  <div className="flex items-center space-x-3">
                    <div className={`p-2.5 rounded-xl ${service.color}`}>
                      <Icon className="h-5 w-5" />
                    </div>
                    <h4 className="font-extrabold text-base text-stone-900 dark:text-white font-serif">{service.title}</h4>
                  </div>
                  <p className="text-stone-500 dark:text-stone-400 text-xs leading-relaxed">{service.desc}</p>
                </div>
                
                <div className="pt-6 mt-8 border-t border-stone-100 dark:border-border-dark/40 flex items-center justify-between">
                  <span className="text-[10px] font-bold text-stone-400 uppercase">{lang === "en" ? "SERVICE PRICE" : "डाउनलोड शुल्क"}</span>
                  <span className="text-base font-extrabold text-primary font-serif">{service.price}</span>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
