import React from "react";
import { Check, ShieldCheck, Scale, FileText, Sparkles, Building, Briefcase } from "lucide-react";

export default function PricingPlans() {
  const advisorPlans = [
    {
      name: "Basic Verified",
      price: "NPR 0",
      period: "forever",
      desc: "Perfect for legal professionals starting out on the MIRA directory.",
      features: [
        "Basic verified listing on directory",
        "Standard search placement",
        "Public contact details display",
        "Email message notifications",
      ],
      commission: "10% commission per successful booking",
      highlight: false,
      badge: "Free"
    },
    {
      name: "Featured Partner",
      price: "NPR 2,500",
      period: "monthly",
      desc: "Designed for active advocates looking to grow their client base.",
      features: [
        "Increased directory visibility (top search results)",
        "Premium 'Featured Partner' badge status",
        "Advanced client insights & profile analytics",
        "Enhanced profile (photos, specializations, office hours)",
        "Priority bookings & customer support",
      ],
      commission: "10% commission per successful booking",
      highlight: true,
      badge: "Popular"
    }
  ];

  const docServices = [
    {
      title: "Basic Legal Forms",
      price: "NPR 100 – 300",
      desc: "Standardized templates for simple notifications, declarations, and administrative templates.",
      icon: FileText,
      color: "bg-primary/10 text-primary"
    },
    {
      title: "Customized Agreements",
      price: "NPR 300 – 700",
      desc: "Tailored contract templates, land leases, tenancy deeds, coparcener partition outlines, and custom clauses.",
      icon: Scale,
      color: "bg-accent/10 text-accent"
    },
    {
      title: "Premium Editable Documents",
      price: "NPR 500 – 1,000",
      desc: "Fully comprehensive, premium editable documents in MS Word (.docx) and PDF formats with detailed compliance comments.",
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
          <span>Plans & Service Pricing</span>
        </div>
        <h2 className="text-3xl font-extrabold font-serif text-stone-900 dark:text-white sm:text-4xl">
          Simple, Transparent Pricing
        </h2>
        <p className="text-stone-500 dark:text-stone-400 text-sm sm:text-base">
          MIRA connects legal professionals and citizens with clear, upfront subscription plans and document services.
        </p>
      </div>

      {/* Grid: Advisor Plans */}
      <div className="space-y-6">
        <div className="border-b border-stone-200/50 dark:border-border-dark pb-4 flex items-center space-x-3">
          <Briefcase className="h-5 w-5 text-primary" />
          <h3 className="text-xl font-bold font-serif text-stone-850 dark:text-white">Legal Advisor Subscriptions</h3>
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
                  <div className="text-[10px] font-bold text-stone-400 uppercase tracking-wider mb-3">What's Included:</div>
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
                <div className="text-[10px] font-bold text-amber-600 dark:text-amber-400 uppercase tracking-wider mb-1">TRANSPARENCY NOTICE</div>
                <div className="text-[11px] text-stone-500 dark:text-stone-400 leading-relaxed font-sans">
                  {plan.commission} on bookings.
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
          <h3 className="text-xl font-bold font-serif text-stone-850 dark:text-white">Document & Contract Services</h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-2">
          {docServices.map((service, idx) => {
            const Icon = service.icon;
            return (
              <div
                key={idx}
                className="bg-white dark:bg-card-dark p-6 border border-stone-200/50 dark:border-border-dark rounded-3xl shadow-sm hover:shadow-md transition-all duration-200 space-y-4"
              >
                <div className="flex items-center space-x-3">
                  <div className={`p-2.5 rounded-xl ${service.color}`}>
                    <Icon className="h-5 w-5" />
                  </div>
                  <h4 className="font-extrabold text-sm text-stone-900 dark:text-white font-serif">{service.title}</h4>
                </div>
                <p className="text-stone-500 dark:text-stone-400 text-xs leading-relaxed">{service.desc}</p>
                <div className="pt-2 border-t border-stone-100 dark:border-border-dark/40 flex items-center justify-between">
                  <span className="text-[10px] font-bold text-stone-400 uppercase">SERVICE PRICE</span>
                  <span className="text-sm font-extrabold text-primary font-serif">{service.price}</span>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
