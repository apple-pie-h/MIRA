import React, { useState, useEffect } from "react";
import { Users, Star, MapPin, Languages, Check, Phone, Mail, Clock, ShieldAlert, X, DollarSign } from "lucide-react";
import { getAdvisors } from "../../services/api";

export default function AdvisorGrid() {
  const [advisors, setAdvisors] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedAdvisor, setSelectedAdvisor] = useState(null);

  // Filters state
  const [district, setDistrict] = useState("");
  const [language, setLanguage] = useState("");
  const [specialization, setSpecialization] = useState("");
  const [mode, setMode] = useState("");

  const districts = ["Kathmandu", "Pokhara", "Lalitpur", "Butwal", "Biratnagar", "Dharan", "Nepalgunj", "Chitwan"];
  const languages = ["Nepali", "English", "Newari", "Gurung", "Maithili", "Awadhi"];
  const modes = ["Online", "In-person"];

  const fetchAdvisors = async () => {
    setLoading(true);
    try {
      const params = {};
      if (district) params.district = district;
      if (language) params.language = language;
      if (specialization) params.specialization = specialization;
      if (mode) params.mode = mode;

      const data = await getAdvisors(params);
      setAdvisors(data);
    } catch (err) {
      console.error("Failed to load advisors", err);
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
            <h3 className="font-bold text-stone-900 dark:text-white font-serif">Legal Advisor Marketplace</h3>
            <p className="text-xs text-stone-500 dark:text-stone-400">Consult advocates specializing in Nepal Land reforms</p>
          </div>
        </div>
      </div>

      {/* Transparency Banner */}
      <div className="p-4 bg-amber-50/60 dark:bg-amber-950/15 border border-amber-200/55 dark:border-amber-900/30 rounded-2xl flex items-start space-x-3 text-xs text-amber-800 dark:text-amber-400 leading-relaxed font-sans">
        <ShieldAlert className="h-5 w-5 text-amber-600 dark:text-amber-500 flex-shrink-0 mt-0.5" />
        <div>
          <span className="font-bold uppercase tracking-wider block text-[10px] mb-0.5">Paid Professional Consultation</span>
          <span>
            Consultation with legal advisors is a premium service and may involve additional fees set directly by the advocate. MIRA acts solely as a directory listing and does not charge or handle appointment bookings.
          </span>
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
          <option value="">All Districts</option>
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
          <option value="">All Languages</option>
          {languages.map((l) => (
            <option key={l} value={l}>{l}</option>
          ))}
        </select>

        {/* Specialization Search */}
        <input
          type="text"
          value={specialization}
          onChange={(e) => setSpecialization(e.target.value)}
          placeholder="Search specialization..."
          className="px-4 py-2.5 bg-stone-50 dark:bg-stone-800/40 border border-stone-200/60 dark:border-border-dark rounded-xl text-xs focus:outline-none focus:border-primary/50 text-stone-700 dark:text-stone-300"
        />

        {/* Mode */}
        <select
          value={mode}
          onChange={(e) => setMode(e.target.value)}
          className="px-4 py-2.5 bg-stone-50 dark:bg-stone-800/40 border border-stone-200/60 dark:border-border-dark rounded-xl text-xs focus:outline-none focus:border-primary/50 text-stone-700 dark:text-stone-300"
        >
          <option value="">All Modes</option>
          {modes.map((m) => (
            <option key={m} value={m}>{m}</option>
          ))}
        </select>
      </div>

      {/* Grid List */}
      {loading ? (
        <div className="py-12 text-center text-sm text-stone-500">Loading advocates...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {advisors.map((adv) => (
            <div
              key={adv.id}
              className="border border-stone-200/50 dark:border-border-dark rounded-[20px] p-5 hover:shadow-md transition-all duration-200 bg-stone-50/20 dark:bg-stone-800/5 flex flex-col justify-between"
            >
              <div className="space-y-4">
                {/* Advisor Top Card Header */}
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-start space-x-3.5">
                    <div className="w-11.5 h-11.5 bg-primary/10 text-primary rounded-xl font-serif text-lg font-bold flex items-center justify-center flex-shrink-0">
                      {adv.name.split(" ").slice(-1)[0][0]}
                    </div>
                    <div>
                      <h4 className="font-bold text-sm text-stone-900 dark:text-white font-serif">{adv.name}</h4>
                      <p className="text-xs text-stone-500 dark:text-stone-400 font-semibold">{adv.specialization}</p>
                    </div>
                  </div>
                </div>

                {/* Paid Service Badge */}
                <div className="flex items-center space-x-1 px-2.5 py-1 bg-amber-50 dark:bg-amber-950/20 text-[10px] font-bold text-amber-700 dark:text-amber-500 rounded-full w-fit">
                  <DollarSign className="h-3 w-3" />
                  <span>Paid Service • Professional Consultation</span>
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
                    <span>{adv.rating.toFixed(1)}</span>
                  </span>
                </div>
              </div>

              <div className="border-t border-stone-100 dark:border-border-dark mt-4 pt-4">
                <button
                  onClick={() => setSelectedAdvisor(adv)}
                  className="w-full py-2 bg-primary/10 hover:bg-primary text-primary hover:text-white font-semibold text-xs rounded-xl transition-all duration-200"
                >
                  View Profile
                </button>
              </div>
            </div>
          ))}
          {advisors.length === 0 && (
            <div className="col-span-full py-12 text-center text-sm text-stone-400">
              No advisors match the search filter.
            </div>
          )}
        </div>
      )}

      {/* Modal Profile view overlay */}
      {selectedAdvisor && (
        <div className="fixed inset-0 bg-stone-900/60 dark:bg-black/80 flex items-center justify-center p-4 z-50 animate-fade-in">
          <div className="bg-white dark:bg-card-dark max-w-lg w-full rounded-[24px] overflow-hidden shadow-2xl relative border border-stone-200/50 dark:border-border-dark p-6 space-y-6">
            <button
              onClick={() => setSelectedAdvisor(null)}
              className="absolute top-4 right-4 p-2 text-stone-400 hover:text-stone-600 dark:hover:text-stone-200 hover:bg-stone-50 dark:hover:bg-stone-800 rounded-full transition-colors"
            >
              <X className="h-4 w-4" />
            </button>

            {/* Profile Header */}
            <div className="flex items-start space-x-4">
              <div className="w-16 h-16 bg-primary/15 text-primary rounded-[20px] font-serif text-2xl font-bold flex items-center justify-center flex-shrink-0">
                {selectedAdvisor.name.split(" ").slice(-1)[0][0]}
              </div>
              <div className="space-y-1">
                <h3 className="text-lg font-bold text-stone-900 dark:text-white font-serif">{selectedAdvisor.name}</h3>
                <p className="text-xs text-primary font-bold">{selectedAdvisor.specialization}</p>
                <div className="flex items-center space-x-1.5 text-xs text-stone-500 dark:text-stone-400">
                  <Star className="h-3.5 w-3.5 text-yellow-500 fill-current" />
                  <span className="font-bold text-stone-800 dark:text-white">{selectedAdvisor.rating.toFixed(1)}</span>
                  <span>({selectedAdvisor.experience_years} years experience)</span>
                </div>
              </div>
            </div>

            {/* Paid service warning banner */}
            <div className="flex items-center space-x-1 px-3 py-1 bg-amber-50 dark:bg-amber-950/20 text-xs font-bold text-amber-700 dark:text-amber-500 rounded-xl w-fit">
              <DollarSign className="h-4.5 w-4.5" />
              <span>Paid Service • Professional Consultation</span>
            </div>

            {/* Bio info */}
            <div className="space-y-2">
              <span className="text-[10px] font-bold text-stone-400 uppercase tracking-wider">Advocate Biography</span>
              <p className="text-xs text-stone-600 dark:text-stone-300 leading-relaxed bg-stone-50/50 dark:bg-stone-800/20 p-4 rounded-xl border border-stone-100/50 dark:border-border-dark">
                {selectedAdvisor.bio}
              </p>
            </div>

            {/* Contact Details */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="flex items-center space-x-3 text-xs text-stone-600 dark:text-stone-300">
                <div className="p-2 bg-stone-100 dark:bg-stone-800 rounded-lg">
                  <Phone className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <div className="text-[10px] text-stone-400 uppercase font-semibold">Phone</div>
                  <div>{selectedAdvisor.phone}</div>
                </div>
              </div>
              <div className="flex items-center space-x-3 text-xs text-stone-600 dark:text-stone-300">
                <div className="p-2 bg-stone-100 dark:bg-stone-800 rounded-lg">
                  <Mail className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <div className="text-[10px] text-stone-400 uppercase font-semibold">Email</div>
                  <div className="break-all">{selectedAdvisor.email}</div>
                </div>
              </div>
              <div className="flex items-center space-x-3 text-xs text-stone-600 dark:text-stone-300">
                <div className="p-2 bg-stone-100 dark:bg-stone-800 rounded-lg">
                  <Clock className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <div className="text-[10px] text-stone-400 uppercase font-semibold">Availability</div>
                  <div>{selectedAdvisor.availability}</div>
                </div>
              </div>
              <div className="flex items-center space-x-3 text-xs text-stone-600 dark:text-stone-300">
                <div className="p-2 bg-stone-100 dark:bg-stone-800 rounded-lg">
                  <Users className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <div className="text-[10px] text-stone-400 uppercase font-semibold">Consultation Mode</div>
                  <div>{selectedAdvisor.consultation_mode.join(", ")}</div>
                </div>
              </div>
            </div>

            {/* Disclaimer block */}
            <div className="p-3.5 bg-stone-100 dark:bg-stone-800 border border-stone-200/50 dark:border-border-dark rounded-xl flex items-start space-x-2 text-[10px] text-stone-500 dark:text-stone-400">
              <ShieldAlert className="h-4.5 w-4.5 text-stone-600 dark:text-stone-550 flex-shrink-0" />
              <span>
                Disclaimer: MIRA does not replace lawyers, courts, or licensed legal professionals. It provides AI-assisted legal education and procedural guidance grounded in Nepal's laws. While we strive for accuracy, users should consult qualified legal professionals for complex, high-risk, or legally binding matters.
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
