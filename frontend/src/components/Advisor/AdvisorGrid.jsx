import React, { useState, useEffect } from "react";
import {
  Users, Star, MapPin, Languages, Phone, Mail, Clock,
  ShieldAlert, X, DollarSign, GraduationCap, BadgeInfo
} from "lucide-react";
import { getAdvisors } from "../../services/api";
import { translations } from "../../utils/translations";

export default function AdvisorGrid({ lang = "en" }) {
  const [advisors, setAdvisors] = useState([]);
  const [loading, setLoading] = useState(false);
  const [fetchError, setFetchError] = useState("");
  const [selectedAdvisor, setSelectedAdvisor] = useState(null);

  const t = translations[lang] || translations.en;

  // Filters state
  const [district, setDistrict] = useState("");
  const [language, setLanguage] = useState("");
  const [specialization, setSpecialization] = useState("");
  const [mode, setMode] = useState("");

  const districts = ["Kathmandu", "Pokhara", "Lalitpur", "Butwal", "Biratnagar", "Dharan", "Nepalgunj", "Chitwan"];
  const languages = ["Nepali", "English", "Newari", "Gurung", "Maithili", "Awadhi"];
  const modes = ["Online", "In-person"];

  const getInitials = (name = "") => {
    const cleaned = name.replace(/\(Demo\)/gi, "").trim();
    const parts = cleaned.split(/\s+/).filter(Boolean);
    if (parts.length === 0) return "DP";
    if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
    return `${parts[0][0]}${parts[parts.length - 1][0]}`.toUpperCase();
  };

  const fetchAdvisors = async () => {
    setLoading(true);
    setFetchError("");
    try {
      const params = {};
      if (district) params.district = district;
      if (language) params.language = language;
      if (specialization) params.specialization = specialization;
      if (mode) params.mode = mode;

      const data = await getAdvisors(params);
      setAdvisors(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error("Failed to load demo advisor profiles", err);
      setFetchError(
        lang === "en"
          ? "Unable to load demo advisor profiles from the backend right now."
          : "अहिले ब्याकएन्डबाट डेमो सल्लाहकार प्रोफाइलहरू लोड गर्न सकिएन।"
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAdvisors();
  }, [district, language, specialization, mode]);

  return (
    <div className="bg-white dark:bg-card-dark border border-stone-200/60 dark:border-border-dark card-rounded p-6 shadow-sm space-y-6 transition-colors duration-300">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 border-b border-stone-100 dark:border-border-dark pb-4">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-primary/10 text-primary rounded-xl">
            <Users className="h-5 w-5" />
          </div>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <h3 className="font-bold text-stone-900 dark:text-white font-serif">{t.advisorsTitle}</h3>
              <span className="px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-wider rounded-full bg-amber-100 dark:bg-amber-950/40 text-amber-800 dark:text-amber-400 border border-amber-200/60 dark:border-amber-800/40">
                {lang === "en" ? "Fictional Demo Data" : "काल्पनिक डेमो डेटा"}
              </span>
            </div>
            <p className="text-xs text-stone-500 dark:text-stone-400">{t.advisorsDesc}</p>
          </div>
        </div>
      </div>

      {/* Prominent Demo Profiles Notice */}
      <div className="p-4 bg-amber-50/80 dark:bg-amber-950/20 border border-amber-300/70 dark:border-amber-800/40 rounded-2xl flex items-start space-x-3 text-xs text-amber-900 dark:text-amber-300 leading-relaxed font-sans">
        <ShieldAlert className="h-5 w-5 text-amber-600 dark:text-amber-400 flex-shrink-0 mt-0.5" />
        <div className="space-y-1">
          <span className="font-bold block">
            Demo Profiles – These profiles are fictional and provided for demonstration purposes only. They do not represent real or verified legal professionals.
          </span>
          {lang === "ne" && (
            <span className="block text-[11px] opacity-90">
              डेमो प्रोफाइल सूचना – यी प्रोफाइलहरू काल्पनिक हुन् र केवल प्रदर्शन उद्देश्यका लागि मात्र प्रदान गरिएका हुन्। यिनले वास्तविक वा प्रमाणित कानूनी पेशेवरहरूको प्रतिनिधित्व गर्दैनन्।
            </span>
          )}
        </div>
      </div>

      {/* Filters Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
        {/* District */}
        <select
          value={district}
          onChange={(e) => setDistrict(e.target.value)}
          className="px-4 py-2.5 bg-stone-50 dark:bg-stone-800/40 border border-stone-200/60 dark:border-border-dark rounded-xl text-xs focus:outline-none focus:border-primary/50 text-stone-700 dark:text-stone-300"
        >
          <option value="">{t.filterDistrict}</option>
          {districts.map((d) => (
            <option key={d} value={d}>{d}</option>
          ))}
        </select>

        {/* Language */}
        <select
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
          className="px-4 py-2.5 bg-stone-50 dark:bg-stone-800/40 border border-stone-200/60 dark:border-border-dark rounded-xl text-xs focus:outline-none focus:border-primary/50 text-stone-700 dark:text-stone-300"
        >
          <option value="">{t.filterLanguage}</option>
          {languages.map((l) => (
            <option key={l} value={l}>{l}</option>
          ))}
        </select>

        {/* Specialization Search */}
        <input
          type="text"
          value={specialization}
          onChange={(e) => setSpecialization(e.target.value)}
          placeholder={lang === "en" ? "Search specialization..." : "विशेषज्ञता खोजी गर्नुहोस्..."}
          className="px-4 py-2.5 bg-stone-50 dark:bg-stone-800/40 border border-stone-200/60 dark:border-border-dark rounded-xl text-xs focus:outline-none focus:border-primary/50 text-stone-700 dark:text-stone-300"
        />

        {/* Mode */}
        <select
          value={mode}
          onChange={(e) => setMode(e.target.value)}
          className="px-4 py-2.5 bg-stone-50 dark:bg-stone-800/40 border border-stone-200/60 dark:border-border-dark rounded-xl text-xs focus:outline-none focus:border-primary/50 text-stone-700 dark:text-stone-300"
        >
          <option value="">{t.filterMode}</option>
          {modes.map((m) => (
            <option key={m} value={m}>{m === "Online" ? t.consultOnline : t.consultInPerson}</option>
          ))}
        </select>
      </div>

      {/* Error State */}
      {fetchError && (
        <div className="p-4 bg-red-50 dark:bg-red-950/20 border border-red-200/60 dark:border-red-900/30 rounded-2xl text-xs text-red-700 dark:text-red-400">
          {fetchError}
        </div>
      )}

      {/* Grid List */}
      {loading ? (
        <div className="py-12 text-center text-sm text-stone-500">
          {lang === "en" ? "Loading demo profiles..." : "डेमो प्रोफाइलहरू लोड हुँदै..."}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {advisors.map((adv) => (
            <div
              key={adv.id}
              className="border border-stone-200/50 dark:border-border-dark rounded-[20px] p-5 hover:shadow-md transition-all duration-200 bg-stone-50/20 dark:bg-stone-800/5 flex flex-col justify-between"
            >
              <div className="space-y-3.5">
                {/* Advisor Top Card Header */}
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-start space-x-3.5">
                    <div
                      className="w-11 h-11 bg-primary/10 text-primary rounded-xl font-serif text-sm font-bold flex items-center justify-center flex-shrink-0 border border-primary/15"
                      aria-hidden="true"
                    >
                      {getInitials(adv.name)}
                    </div>
                    <div>
                      <h4 className="font-bold text-sm text-stone-900 dark:text-white font-serif">{adv.name}</h4>
                      <p className="text-xs text-stone-500 dark:text-stone-400 font-semibold">{adv.specialization}</p>
                    </div>
                  </div>
                </div>

                {/* Demo Profile & Availability Badges */}
                <div className="flex flex-wrap items-center gap-1.5">
                  <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 bg-amber-50 dark:bg-amber-950/25 text-[10px] font-bold text-amber-800 dark:text-amber-400 rounded-full border border-amber-200/50 dark:border-amber-800/30">
                    <BadgeInfo className="h-3 w-3" />
                    <span>{lang === "en" ? "Demo Profile • Sample Data" : "डेमो प्रोफाइल • नमूना डेटा"}</span>
                  </span>
                  {adv.availability_status && (
                    <span className="inline-flex items-center px-2.5 py-0.5 bg-stone-100 dark:bg-stone-800 text-[10px] font-semibold text-stone-600 dark:text-stone-300 rounded-full">
                      {adv.availability_status}
                    </span>
                  )}
                </div>

                {/* Sample Qualification & Fee */}
                <div className="space-y-1 text-[11px] text-stone-600 dark:text-stone-400">
                  {adv.qualification && (
                    <div className="flex items-center space-x-1.5">
                      <GraduationCap className="h-3.5 w-3.5 text-primary flex-shrink-0" />
                      <span>{adv.qualification}</span>
                    </div>
                  )}
                  {adv.consultation_fee && (
                    <div className="flex items-center space-x-1.5">
                      <DollarSign className="h-3.5 w-3.5 text-primary flex-shrink-0" />
                      <span>{adv.consultation_fee}</span>
                    </div>
                  )}
                </div>

                <p className="text-xs text-stone-600 dark:text-stone-400 line-clamp-3 leading-relaxed">
                  {adv.bio}
                </p>

                {/* Badges/Meta */}
                <div className="flex flex-wrap gap-1.5 pt-1 text-[10px]">
                  <span className="inline-flex items-center space-x-1 px-2.5 py-1 bg-stone-100 dark:bg-stone-800 rounded-full text-stone-600 dark:text-stone-300">
                    <MapPin className="h-3 w-3 text-primary" />
                    <span>{adv.district}</span>
                  </span>
                  <span className="inline-flex items-center space-x-1 px-2.5 py-1 bg-stone-100 dark:bg-stone-800 rounded-full text-stone-600 dark:text-stone-300">
                    <Languages className="h-3 w-3 text-primary" />
                    <span>{adv.languages.join(", ")}</span>
                  </span>
                  <span className="inline-flex items-center space-x-1 px-2.5 py-1 bg-yellow-50 dark:bg-yellow-950/20 rounded-full text-yellow-700 dark:text-yellow-500">
                    <Star className="h-3 w-3 fill-current" />
                    <span>{adv.rating.toFixed(1)} (Sample)</span>
                  </span>
                </div>
              </div>

              <div className="border-t border-stone-100 dark:border-border-dark mt-4 pt-4">
                <button
                  onClick={() => setSelectedAdvisor(adv)}
                  className="w-full py-2 bg-primary/10 hover:bg-primary text-primary hover:text-white font-semibold text-xs rounded-xl transition-all duration-200"
                >
                  {lang === "en" ? "View Demo Profile" : "डेमो प्रोफाइल हेर्नुहोस्"}
                </button>
              </div>
            </div>
          ))}
          {advisors.length === 0 && !fetchError && (
            <div className="col-span-full py-12 text-center text-sm text-stone-400">
              {lang === "en" ? "No demo profiles match the search filter." : "खोजिएको फिल्टरसँग मिल्ने कुनै डेमो प्रोफाइलहरू फेला परेनन्।"}
            </div>
          )}
        </div>
      )}

      {/* Modal Profile view overlay */}
      {selectedAdvisor && (
        <div className="fixed inset-0 bg-stone-900/60 dark:bg-black/80 flex items-center justify-center p-4 z-50 animate-fade-in">
          <div className="bg-white dark:bg-card-dark max-w-lg w-full rounded-[24px] overflow-hidden shadow-2xl relative border border-stone-200/50 dark:border-border-dark p-6 space-y-5 max-h-[90vh] overflow-y-auto">
            <button
              onClick={() => setSelectedAdvisor(null)}
              className="absolute top-4 right-4 p-2 text-stone-400 hover:text-stone-600 dark:hover:text-stone-200 hover:bg-stone-50 dark:hover:bg-stone-800 rounded-full transition-colors"
              aria-label="Close modal"
            >
              <X className="h-4 w-4" />
            </button>

            {/* Profile Header */}
            <div className="flex items-start space-x-4">
              <div className="w-16 h-16 bg-primary/15 text-primary rounded-[20px] font-serif text-xl font-bold flex items-center justify-center flex-shrink-0">
                {getInitials(selectedAdvisor.name)}
              </div>
              <div className="space-y-1">
                <h3 className="text-lg font-bold text-stone-900 dark:text-white font-serif">{selectedAdvisor.name}</h3>
                <p className="text-xs text-primary font-bold">{selectedAdvisor.specialization}</p>
                {selectedAdvisor.qualification && (
                  <p className="text-[11px] text-stone-500 dark:text-stone-400">{selectedAdvisor.qualification}</p>
                )}
                <div className="flex items-center space-x-1.5 text-xs text-stone-500 dark:text-stone-400">
                  <Star className="h-3.5 w-3.5 text-yellow-500 fill-current" />
                  <span className="font-bold text-stone-800 dark:text-white">{selectedAdvisor.rating.toFixed(1)}</span>
                  <span>({selectedAdvisor.experience_years} {lang === "en" ? "years sample experience" : "वर्षको नमूना अनुभव"})</span>
                </div>
              </div>
            </div>

            {/* Demo Profile Warning Banner */}
            <div className="p-3 bg-amber-50 dark:bg-amber-950/25 border border-amber-200/70 dark:border-amber-800/40 rounded-xl flex items-start space-x-2 text-[11px] font-semibold text-amber-800 dark:text-amber-300">
              <ShieldAlert className="h-4 w-4 flex-shrink-0 mt-0.5" />
              <span>
                Demo Profiles – These profiles are fictional and provided for demonstration purposes only. They do not represent real or verified legal professionals.
              </span>
            </div>

            {/* Bio info */}
            <div className="space-y-2">
              <span className="text-[10px] font-bold text-stone-400 uppercase tracking-wider">
                {lang === "en" ? "Sample Profile Summary" : "नमूना प्रोफाइल सारांश"}
              </span>
              <p className="text-xs text-stone-600 dark:text-stone-300 leading-relaxed bg-stone-50/50 dark:bg-stone-800/20 p-4 rounded-xl border border-stone-100/50 dark:border-border-dark">
                {selectedAdvisor.bio}
              </p>
            </div>

            {/* Sample Metadata Details */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="flex items-center space-x-3 text-xs text-stone-600 dark:text-stone-300">
                <div className="p-2 bg-stone-100 dark:bg-stone-800 rounded-lg">
                  <DollarSign className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <div className="text-[10px] text-stone-400 uppercase font-semibold">{lang === "en" ? "Sample Fee" : "नमूना शुल्क"}</div>
                  <div>{selectedAdvisor.consultation_fee || "Sample Fee Only"}</div>
                </div>
              </div>
              <div className="flex items-center space-x-3 text-xs text-stone-600 dark:text-stone-300">
                <div className="p-2 bg-stone-100 dark:bg-stone-800 rounded-lg">
                  <Clock className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <div className="text-[10px] text-stone-400 uppercase font-semibold">{lang === "en" ? "Sample Availability" : "नमूना उपलब्धता"}</div>
                  <div>{selectedAdvisor.availability}</div>
                </div>
              </div>
              <div className="flex items-center space-x-3 text-xs text-stone-600 dark:text-stone-300">
                <div className="p-2 bg-stone-100 dark:bg-stone-800 rounded-lg">
                  <Phone className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <div className="text-[10px] text-stone-400 uppercase font-semibold">{lang === "en" ? "Sample Phone" : "नमूना फोन"}</div>
                  <div>{selectedAdvisor.phone}</div>
                </div>
              </div>
              <div className="flex items-center space-x-3 text-xs text-stone-600 dark:text-stone-300">
                <div className="p-2 bg-stone-100 dark:bg-stone-800 rounded-lg">
                  <Mail className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <div className="text-[10px] text-stone-400 uppercase font-semibold">{lang === "en" ? "Sample Email" : "नमूना इमेल"}</div>
                  <div className="break-all">{selectedAdvisor.email}</div>
                </div>
              </div>
              <div className="flex items-center space-x-3 text-xs text-stone-600 dark:text-stone-300 sm:col-span-2">
                <div className="p-2 bg-stone-100 dark:bg-stone-800 rounded-lg">
                  <Users className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <div className="text-[10px] text-stone-400 uppercase font-semibold">{lang === "en" ? "Sample Consultation Mode" : "नमूना परामर्श विधि"}</div>
                  <div>{selectedAdvisor.consultation_mode.map(m => m === "Online" ? t.consultOnline : t.consultInPerson).join(", ")}</div>
                </div>
              </div>
            </div>

            {/* Disclaimer block */}
            <div className="p-3.5 bg-stone-100 dark:bg-stone-800 border border-stone-200/50 dark:border-border-dark rounded-xl flex items-start space-x-2 text-[10px] text-stone-500 dark:text-stone-400">
              <ShieldAlert className="h-4 w-4 text-stone-600 dark:text-stone-400 flex-shrink-0 mt-0.5" />
              <span>
                {lang === "en"
                  ? "Disclaimer: MIRA does not replace lawyers, courts, or licensed legal professionals. All advisor listings above are fictional demonstration profiles."
                  : "अस्वीकरण: महिरा (MIRA) ले वकील, अदालत वा इजाजतपत्र प्राप्त कानूनी पेशेवरहरूलाई प्रतिस्थापन गर्दैन। माथिका सबै सल्लाहकार विवरणहरू काल्पनिक डेमो प्रोफाइलहरू मात्र हुन्।"}
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
