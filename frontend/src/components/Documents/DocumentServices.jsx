import React, { useState, useEffect } from "react";
import { FileText, ArrowLeft, ArrowRight, Download, Sparkles, User, Briefcase, Calendar, MapPin, DollarSign, FileCheck, Info } from "lucide-react";
import { translations } from "../../utils/translations";

export default function DocumentServices({ lang = "en" }) {
  const [step, setStep] = useState("catalogue"); // catalogue, wizard, preview
  const [selectedForm, setSelectedForm] = useState(null);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});

  const t = translations[lang] || translations.en;

  const formCatalogue = [
    {
      id: "purchase_info",
      title: lang === "en" ? "Property Purchase Information Form" : "सम्पत्ति खरीद सूचना फारम",
      desc: lang === "en"
        ? "Official record form required to capture property transaction details, buyer details, and plot identification."
        : "सम्पत्ति कारोबार विवरण, खरीदकर्ताको विवरण, र जग्गाको कित्ता पहिचान गर्न आवश्यक आधिकारिक फारम।",
      category: lang === "en" ? "Property Transactions" : "सम्पत्ति कारोबार",
      questions: [
        { key: "buyerName", label: lang === "en" ? "Full Name of the Buyer" : "खरीदकर्ताको पूरा नाम", placeholder: lang === "en" ? "e.g., Ram Bahadur Thapa" : "जस्तै: राम बहादुर थापा", type: "text" },
        { key: "buyerAge", label: lang === "en" ? "Age of the Buyer" : "खरीदकर्ताको उमेर", placeholder: lang === "en" ? "e.g., 34" : "जस्तै: ३४", type: "number" },
        { key: "buyerNationality", label: lang === "en" ? "Nationality" : "राष्ट्रियता", placeholder: lang === "en" ? "e.g., Nepalese" : "जस्तै: नेपाली", type: "text" },
        { key: "buyerCitizenship", label: lang === "en" ? "Citizenship Certificate Number" : "नागरिकता प्रमाणपत्र नम्बर", placeholder: lang === "en" ? "e.g., 45-01-72-00342" : "जस्तै: ४५-०१-७२-००३४२", type: "text" },
        { key: "sellerName", label: lang === "en" ? "Full Name of the Seller" : "विक्रेताको पूरा नाम", placeholder: lang === "en" ? "e.g., Krishna Prasad Oli" : "जस्तै: कृष्ण प्रसाद ओली", type: "text" },
        { key: "plotId", label: lang === "en" ? "Land Plot ID (Kitta Number)" : "जग्गाको कित्ता नम्बर", placeholder: lang === "en" ? "e.g., Plot 104" : "जस्तै: कित्ता नं १०४", type: "text" },
        { key: "district", label: lang === "en" ? "District / Location" : "जिल्ला / स्थान", placeholder: lang === "en" ? "e.g., Kaski, Pokhara" : "जस्तै: कास्की, पोखरा", type: "text" },
        { key: "transactionValue", label: lang === "en" ? "Transaction Value (NPR)" : "कारोबार रकम (रु)", placeholder: lang === "en" ? "e.g., 3,500,000" : "जस्तै: ३५,००,०००", type: "text" }
      ]
    },
    {
      id: "tax_clearance",
      title: lang === "en" ? "Tax Clearance Request Form" : "कर चुक्ता अनुरोध फारम",
      desc: lang === "en"
        ? "Request application form addressed to local municipalities seeking official clearance certification for land and property tax accounts."
        : "जग्गा र सम्पत्ति कर खाताहरूको लागि आधिकारिक कर चुक्ता प्रमाणपत्र माग गर्न स्थानीय नगरपालिकालाई पठाइने निवेदन फारम।",
      category: lang === "en" ? "Municipal Services" : "नगरपालिका सेवाहरू",
      questions: [
        { key: "taxpayerName", label: lang === "en" ? "Taxpayer Full Name" : "करदाताको पूरा नाम", placeholder: lang === "en" ? "e.g., Hari Kumari Shrestha" : "जस्तै: हरी कुमारी श्रेष्ठ", type: "text" },
        { key: "taxpayerId", label: lang === "en" ? "Taxpayer Identification Number (PAN/PIN)" : "करदाता पहिचान नम्बर (PAN/PIN)", placeholder: lang === "en" ? "e.g., PAN-902341203" : "जस्तै: PAN-९०२३४१२०३", type: "text" },
        { key: "propertyAddress", label: lang === "en" ? "Property Address (Ward/Municipality)" : "सम्पत्ति रहेको ठेगाना (वडा/गाउँपालिका/नगरपालिका)", placeholder: lang === "en" ? "e.g., Ward 8, Pokhara Metropolitan" : "जस्तै: वडा ८, पोखरा महानगरपालिका", type: "text" },
        { key: "taxYear", label: lang === "en" ? "Fiscal Tax Year" : "आर्थिक वर्ष", placeholder: lang === "en" ? "e.g., 2082/2083" : "जस्तै: २०८२/२०८३", type: "text" },
        { key: "annualTaxPaid", label: lang === "en" ? "Annual Property Tax Amount Paid (NPR)" : "वार्षिक सम्पत्ति कर चुक्ता रकम (रु)", placeholder: lang === "en" ? "e.g., 12,500" : "जस्तै: १२,५००", type: "text" }
      ]
    },
    {
      id: "buyer_declaration",
      title: lang === "en" ? "Buyer Ceiling Declaration Form" : "खरीदकर्ताको हदबन्दी स्वघोषणा फारम",
      desc: lang === "en"
        ? "Statutory self-declaration form verifying that the buyer's cumulative holdings comply with the upper limits set by the Lands Act."
        : "खरीदकर्ताको जम्मा जग्गा प्रचलित भूमि ऐनले तोकेको हदबन्दी सीमाभित्र रहेको स्वघोषणा गर्ने फारम।",
      category: lang === "en" ? "Compliance & Declarations" : "कानूनी अनुपालन र स्वघोषणा",
      questions: [
        { key: "declarantName", label: lang === "en" ? "Full Name of the Declarant" : "घोषणाकर्ताको पूरा नाम", placeholder: lang === "en" ? "e.g., Dr. Rajesh Kumar Yadav" : "जस्तै: डा. राजेश कुमार यादव", type: "text" },
        { key: "declarantAddress", label: lang === "en" ? "Permanent Address" : "स्थायी ठेगाना", placeholder: lang === "en" ? "e.g., Birgunj Ward 4" : "जस्तै: वीरगञ्ज वडा ४", type: "text" },
        { key: "citizenshipNo", label: lang === "en" ? "Citizenship Certificate Number" : "नागरिकता प्रमाणपत्र नम्बर", placeholder: lang === "en" ? "e.g., 12-02-69-02391" : "जस्तै: १२-०२-६९-०२३९१", type: "text" },
        { key: "currentHoldingSize", label: lang === "en" ? "Current Land Holdings Size" : "हालको जग्गाको स्वामित्व आकार", placeholder: lang === "en" ? "e.g., 2 Bigaha or 10 Ropani" : "जस्तै: २ बिघा वा १० रोपनी", type: "text" }
      ]
    }
  ];

  // Whenever the language changes, if a form is currently selected, find the translated equivalent
  useEffect(() => {
    if (selectedForm) {
      const updated = formCatalogue.find(f => f.id === selectedForm.id);
      if (updated) {
        setSelectedForm(updated);
      }
    }
  }, [lang]);

  const handleSelectForm = (form) => {
    setSelectedForm(form);
    setCurrentQuestionIndex(0);
    setAnswers({});
    setStep("wizard");
  };

  const handleNextQuestion = () => {
    if (currentQuestionIndex < selectedForm.questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    } else {
      setStep("preview");
    }
  };

  const handlePrevQuestion = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(currentQuestionIndex - 1);
    } else {
      setStep("catalogue");
    }
  };

  const handleInputChange = (key, val) => {
    setAnswers({ ...answers, [key]: val });
  };

  const handleDownloadPDF = () => {
    const printWindow = window.open("", "_blank");
    const htmlContent = `
      <html>
        <head>
          <title>${selectedForm.title}</title>
          <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
            body {
              font-family: 'Inter', sans-serif;
              color: #1c1917;
              padding: 40px;
              line-height: 1.6;
              font-size: 14px;
            }
            .header {
              text-align: center;
              margin-bottom: 40px;
              border-bottom: 2px double #78716c;
              padding-bottom: 20px;
            }
            .header h1 {
              font-size: 22px;
              margin: 0 0 5px 0;
              text-transform: uppercase;
              letter-spacing: 1px;
            }
            .header p {
              margin: 0;
              font-size: 11px;
              color: #57534e;
              text-transform: uppercase;
              font-weight: 600;
              letter-spacing: 0.5px;
            }
            .stamp {
              border: 1px solid #dc2626;
              color: #dc2626;
              display: inline-block;
              padding: 5px 15px;
              font-size: 10px;
              font-weight: 800;
              text-transform: uppercase;
              border-radius: 4px;
              transform: rotate(-3deg);
              margin-top: 10px;
            }
            .title {
              text-align: center;
              font-size: 16px;
              font-weight: 800;
              margin-bottom: 30px;
              text-decoration: underline;
              text-transform: uppercase;
            }
            .meta-info {
              margin-bottom: 30px;
              border: 1px solid #e7e5e4;
              padding: 15px 20px;
              border-radius: 8px;
            }
            .meta-info table {
              width: 100%;
              border-collapse: collapse;
            }
            .meta-info td {
              padding: 6px 0;
              font-size: 13px;
            }
            .meta-info td.label {
              font-weight: 600;
              color: #44403c;
              width: 40%;
            }
            .content-section {
              text-align: justify;
              margin-bottom: 40px;
            }
            .signatures {
              margin-top: 60px;
              display: flex;
              justify-content: space-between;
            }
            .sig-block {
              text-align: center;
              width: 40%;
            }
            .sig-line {
              border-top: 1px solid #78716c;
              margin-top: 50px;
              padding-top: 5px;
              font-size: 12px;
              font-weight: 600;
            }
            @media print {
              body { padding: 20px; }
              .no-print { display: none; }
            }
          </style>
        </head>
        <body>
          <div class="header">
            <h1>${t.docServicesHeaderMain}</h1>
            <p>${t.docServicesHeaderSub}</p>
            <div class="stamp">${t.docServicesAuditDraft}</div>
          </div>

          <div class="title">${selectedForm.title}</div>

          <div class="meta-info">
            <table>
              <tbody>
                ${Object.entries(answers).map(([key, val]) => {
                  const q = selectedForm.questions.find(item => item.key === key);
                  return `
                    <tr>
                      <td class="label">${q ? q.label : key}</td>
                      <td>: &nbsp; <strong>${val || "N/A"}</strong></td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>

          <div class="content-section">
            <p>${t.docServicesDeclaration}</p>
            <p>${t.docServicesDeclSub}</p>
          </div>

          <div class="signatures">
            <div class="sig-block">
              <div class="sig-line">${t.docServicesSigApplicant}</div>
              <div style="font-size:10px; color:#57534e; margin-top:3px;">${t.docServicesDate}: ${new Date().toLocaleDateString()}</div>
            </div>
            <div class="sig-block">
              <div class="sig-line">${t.docServicesSigRegistrar}</div>
              <div style="font-size:10px; color:#57534e; margin-top:3px;">MIRA Automated Portal</div>
            </div>
          </div>

          <script>
            window.onload = function() {
              window.print();
              setTimeout(function() { window.close(); }, 500);
            };
          </script>
        </body>
      </html>
    `;
    printWindow.document.write(htmlContent);
    printWindow.document.close();
  };

  return (
    <div className="space-y-8 animate-fade-in font-sans">
      {/* Catalogue View */}
      {step === "catalogue" && (
        <div className="space-y-6">
          <div className="max-w-2xl space-y-2">
            <div className="inline-flex items-center space-x-2 px-3 py-1 bg-primary/10 text-primary rounded-full text-xs font-bold uppercase tracking-wider">
              <Sparkles className="h-4 w-4" />
              <span>{t.docServicesTitle}</span>
            </div>
            <h2 className="text-2xl sm:text-3xl font-extrabold font-serif text-stone-900 dark:text-white">
              {t.docServicesTitle}
            </h2>
            <p className="text-stone-500 dark:text-stone-400 text-sm">
              {t.docServicesDesc}
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {formCatalogue.map((form) => (
              <div
                key={form.id}
                onClick={() => handleSelectForm(form)}
                className="bg-white dark:bg-card-dark p-6 border border-stone-200/50 dark:border-border-dark rounded-3xl shadow-sm hover:shadow-md cursor-pointer hover:border-primary/45 transition-all duration-200 flex flex-col justify-between space-y-6 group"
              >
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-bold text-primary uppercase tracking-wider bg-primary/5 dark:bg-primary/15 px-2.5 py-1 rounded-full">
                      {form.category}
                    </span>
                  </div>
                  <h3 className="font-extrabold text-stone-900 dark:text-white font-serif group-hover:text-primary transition-colors text-base">
                    {form.title}
                  </h3>
                  <p className="text-stone-500 dark:text-stone-400 text-xs leading-relaxed">
                    {form.desc}
                  </p>
                </div>
                <div className="pt-4 border-t border-stone-100 dark:border-border-dark/40 flex items-center justify-between text-xs text-primary font-bold">
                  <span>{t.docServicesWizardStart}</span>
                  <ArrowRight className="h-4 w-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Wizard Form View */}
      {step === "wizard" && selectedForm && (
        <div className="max-w-2xl mx-auto bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark rounded-3xl p-6 sm:p-8 shadow-sm space-y-6 relative overflow-hidden">
          {/* Header progress info */}
          <div className="space-y-2">
            <button
              onClick={() => setStep("catalogue")}
              className="flex items-center space-x-1 text-xs text-stone-400 hover:text-stone-600 dark:hover:text-stone-300 font-medium"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              <span>{t.docServicesWizardCancel}</span>
            </button>
            <h3 className="text-lg font-extrabold font-serif text-stone-900 dark:text-white mt-2">
              {selectedForm.title}
            </h3>
            <div className="w-full bg-stone-100 dark:bg-stone-850 h-1.5 rounded-full overflow-hidden">
              <div
                className="bg-primary h-full transition-all duration-300"
                style={{ width: `${((currentQuestionIndex + 1) / selectedForm.questions.length) * 100}%` }}
              />
            </div>
            <div className="text-[10px] text-stone-450 font-bold uppercase tracking-wider flex justify-between">
              <span>{t.docServicesWizardQuestion} {currentQuestionIndex + 1} {t.docServicesWizardOf} {selectedForm.questions.length}</span>
              <span>{Math.round(((currentQuestionIndex + 1) / selectedForm.questions.length) * 100)}% {t.docServicesWizardComplete}</span>
            </div>
          </div>

          {/* Interactive Question Input Box */}
          <div className="py-6 space-y-4">
            <label className="text-sm sm:text-base font-bold text-stone-850 dark:text-white block">
              {selectedForm.questions[currentQuestionIndex].label}
            </label>
            <input
              type={selectedForm.questions[currentQuestionIndex].type}
              value={answers[selectedForm.questions[currentQuestionIndex].key] || ""}
              onChange={(e) => handleInputChange(selectedForm.questions[currentQuestionIndex].key, e.target.value)}
              placeholder={selectedForm.questions[currentQuestionIndex].placeholder}
              onKeyDown={(e) => {
                if (e.key === "Enter" && (answers[selectedForm.questions[currentQuestionIndex].key] || "").trim()) {
                  handleNextQuestion();
                }
              }}
              className="w-full px-4 py-3 bg-stone-50 dark:bg-stone-850/40 border border-stone-200/60 dark:border-border-dark rounded-2xl text-sm focus:outline-none focus:border-primary/50 text-stone-850 dark:text-white font-sans"
              autoFocus
            />
          </div>

          {/* Wizard Buttons */}
          <div className="pt-4 border-t border-stone-100 dark:border-border-dark/45 flex justify-between">
            <button
              onClick={handlePrevQuestion}
              className="px-5 py-2.5 border border-stone-200/60 dark:border-border-dark text-stone-600 dark:text-stone-300 text-xs font-bold rounded-2xl hover:bg-stone-50 dark:hover:bg-stone-800 transition-colors flex items-center space-x-1"
            >
              <ArrowLeft className="h-4 w-4" />
              <span>{t.back}</span>
            </button>
            <button
              onClick={handleNextQuestion}
              disabled={!(answers[selectedForm.questions[currentQuestionIndex].key] || "").trim()}
              className="px-5 py-2.5 bg-primary hover:bg-primary-hover text-white text-xs font-bold rounded-2xl shadow-md transition-all duration-200 flex items-center space-x-1 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <span>{currentQuestionIndex === selectedForm.questions.length - 1 ? t.preview : t.next}</span>
              <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}

      {/* Preview View */}
      {step === "preview" && selectedForm && (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
            <div className="space-y-1">
              <button
                onClick={() => setStep("wizard")}
                className="flex items-center space-x-1 text-xs text-stone-400 hover:text-stone-600 dark:hover:text-stone-300 font-medium"
              >
                <ArrowLeft className="h-3.5 w-3.5" />
                <span>{t.back}</span>
              </button>
              <h3 className="text-xl font-extrabold font-serif text-stone-900 dark:text-white">
                {t.docServicesDraftPreview}
              </h3>
            </div>
            <button
              onClick={handleDownloadPDF}
              className="px-5 py-3 bg-green-600 hover:bg-green-700 text-white text-xs font-bold rounded-2xl shadow-md transition-all duration-250 flex items-center space-x-2"
            >
              <Download className="h-4 w-4" />
              <span>{t.printDownload}</span>
            </button>
          </div>

          {/* Standard Form Visualizer Container */}
          <div className="bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark rounded-3xl p-6 sm:p-10 shadow-sm max-w-3xl mx-auto space-y-8 font-sans text-stone-850 dark:text-stone-200 transition-colors duration-300 text-sm">
            {/* Template Header block */}
            <div className="border-b-2 border-double border-stone-300 dark:border-stone-700 pb-6 text-center space-y-1">
              <h4 className="text-lg font-bold font-serif uppercase tracking-wider text-stone-900 dark:text-white">{t.docServicesHeaderMain}</h4>
              <p className="text-[10px] text-stone-400 dark:text-stone-500 uppercase tracking-widest font-semibold">{t.docServicesHeaderSub}</p>
              <div className="inline-block mt-2 px-3 py-0.5 border border-red-500/30 text-[9px] font-bold text-red-500 rounded uppercase tracking-wider bg-red-500/5 select-none">
                {t.docServicesAuditDraft}
              </div>
            </div>

            <h5 className="text-center font-extrabold text-stone-900 dark:text-white underline uppercase tracking-wider">
              {selectedForm.title}
            </h5>

            {/* Filled Metadata Fields Grid */}
            <div className="bg-stone-50 dark:bg-stone-850/40 border border-stone-200/50 dark:border-border-dark p-6 rounded-2xl space-y-3 font-sans">
              {Object.entries(answers).map(([key, val]) => {
                const q = selectedForm.questions.find(item => item.key === key);
                return (
                  <div key={key} className="grid grid-cols-3 gap-2 border-b border-stone-100 dark:border-stone-850/30 pb-2 last:border-0 last:pb-0">
                    <span className="font-semibold text-stone-500 dark:text-stone-400 text-xs uppercase tracking-wider">{q ? q.label : key}</span>
                    <span className="col-span-2 text-stone-900 dark:text-white font-bold">: &nbsp; {val || "N/A"}</span>
                  </div>
                );
              })}
            </div>

            {/* Self Declarations */}
            <div className="space-y-4 leading-relaxed text-justify text-stone-650 dark:text-stone-350 text-xs">
              <p>{t.docServicesDeclaration}</p>
              <p>{t.docServicesDeclSub}</p>
            </div>

            {/* Signature fields visualizer */}
            <div className="pt-10 flex justify-between text-center text-xs">
              <div className="w-[45%] space-y-1">
                <div className="border-t border-stone-300 dark:border-stone-700 pt-3 font-semibold text-stone-800 dark:text-white">{t.docServicesSigApplicant}</div>
                <div className="text-[10px] text-stone-450">{t.docServicesDate}: {new Date().toLocaleDateString()}</div>
              </div>
              <div className="w-[45%] space-y-1">
                <div className="border-t border-stone-300 dark:border-stone-700 pt-3 font-semibold text-stone-800 dark:text-white">{t.docServicesSigRegistrar}</div>
                <div className="text-[10px] text-stone-450">MIRA Automated Portal</div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
