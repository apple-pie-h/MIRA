import React from 'react';
import Sidebar from './components/Sidebar';
import HeaderNavigation from './components/HeaderNavigation';

export default function App() {
  // Sample contract data
  const contracts = [
    {
      id: 'DOC-8492',
      title: 'Acme Corp Master Services Agreement',
      category: 'Vendor Agreements',
      vendor: 'Acme Corp',
      status: 'Active',
      risk: 'Low',
      expiry: 'Oct 14, 2026',
    },
    {
      id: 'DOC-9102',
      title: 'Globex Cloud Infrastructure SLA',
      category: 'Vendor Agreements',
      vendor: 'Globex Inc.',
      status: 'Expiring',
      risk: 'High',
      expiry: 'Aug 02, 2026',
    },
    {
      id: 'DOC-3321',
      title: 'Soylent Software Licensing Terms',
      category: 'Vendor Agreements',
      vendor: 'Soylent Co.',
      status: 'Reviewing',
      risk: 'High',
      expiry: 'Dec 20, 2026',
    },
  ];

  return (
    <div className="flex min-h-screen bg-slate-50 font-sans text-slate-800">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Container */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Navigation */}
        <HeaderNavigation />

        {/* Dashboard Main Content */}
        <main className="p-8 space-y-6 flex-1 overflow-y-auto">
          {/* Top Metrics Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <div className="bg-white p-5 rounded-xl border border-slate-200/80 shadow-sm">
              <p className="text-xs font-mono font-medium text-slate-500 uppercase tracking-wider">
                Active Contracts
              </p>
              <div className="mt-2 flex items-baseline justify-between">
                <span className="text-3xl font-bold text-slate-900">12</span>
                <span className="text-xs font-medium text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded-full">
                  +2 this month
                </span>
              </div>
            </div>

            <div className="bg-white p-5 rounded-xl border border-slate-200/80 shadow-sm">
              <p className="text-xs font-mono font-medium text-slate-500 uppercase tracking-wider">
                Expiring Soon
              </p>
              <div className="mt-2 flex items-baseline justify-between">
                <span className="text-3xl font-bold text-amber-600">1</span>
                <span className="text-xs font-medium text-amber-700 bg-amber-50 px-2 py-0.5 rounded-full">
                  Action required
                </span>
              </div>
            </div>

            <div className="bg-white p-5 rounded-xl border border-slate-200/80 shadow-sm">
              <p className="text-xs font-mono font-medium text-slate-500 uppercase tracking-wider">
                High Risk Flagged
              </p>
              <div className="mt-2 flex items-baseline justify-between">
                <span className="text-3xl font-bold text-red-600">2</span>
                <span className="text-xs font-medium text-red-700 bg-red-50 px-2 py-0.5 rounded-full">
                  Clauses flagged
                </span>
              </div>
            </div>
          </div>

          {/* Table Container */}
          <div className="bg-white rounded-xl border border-slate-200/80 shadow-sm overflow-hidden">
            {/* Table Header Controls */}
            <div className="p-4 border-b border-slate-100 flex flex-wrap items-center justify-between gap-4 bg-slate-50/50">
              <div className="flex items-center gap-2">
                <button className="px-3 py-1.5 text-xs font-semibold bg-slate-900 text-white rounded-md">
                  All
                </button>
                <button className="px-3 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-200/60 rounded-md transition-colors">
                  Expiring
                </button>
                <button className="px-3 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-200/60 rounded-md transition-colors">
                  High Risk
                </button>
              </div>

              <div className="flex items-center gap-3">
                <select className="text-xs font-mono bg-white border border-slate-200 rounded-md px-2.5 py-1.5 text-slate-600 outline-none">
                  <option>Sort by Expiry</option>
                  <option>Sort by Name</option>
                  <option>Sort by Risk Level</option>
                </select>
              </div>
            </div>

            {/* Table Content */}
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-600">
                <thead className="bg-slate-50 font-mono text-xs text-slate-400 uppercase border-b border-slate-100">
                  <tr>
                    <th className="px-6 py-3 font-medium">Document</th>
                    <th className="px-6 py-3 font-medium">Vendor</th>
                    <th className="px-6 py-3 font-medium">Status</th>
                    <th className="px-6 py-3 font-medium">Risk Flag</th>
                    <th className="px-6 py-3 font-medium">Expiration</th>
                    <th className="px-6 py-3 font-medium text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {contracts.map((item) => (
                    <tr key={item.id} className="hover:bg-slate-50/60 transition-colors">
                      <td className="px-6 py-4">
                        <div className="font-semibold text-slate-900">{item.title}</div>
                        <div className="text-xs font-mono text-slate-400">{item.id}</div>
                      </td>
                      <td className="px-6 py-4 font-medium text-slate-700">{item.vendor}</td>
                      <td className="px-6 py-4">
                        <span
                          className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                            item.status === 'Active'
                              ? 'bg-emerald-50 text-emerald-700'
                              : item.status === 'Expiring'
                              ? 'bg-amber-50 text-amber-700'
                              : 'bg-slate-100 text-slate-700'
                          }`}
                        >
                          {item.status}
                        </span>
                      </td>
                      <td className="px-6 py-4">
                        <span
                          className={`inline-flex items-center gap-1.5 text-xs font-mono font-semibold ${
                            item.risk === 'High' ? 'text-red-600' : 'text-slate-500'
                          }`}
                        >
                          <span
                            className={`w-1.5 h-1.5 rounded-full ${
                              item.risk === 'High' ? 'bg-red-500 animate-pulse' : 'bg-slate-400'
                            }`}
                          />
                          {item.risk}
                        </span>
                      </td>
                      <td className="px-6 py-4 font-mono text-xs text-slate-500">{item.expiry}</td>
                      <td className="px-6 py-4 text-right">
                        <button className="text-xs font-semibold text-slate-700 hover:text-slate-900 underline">
                          View Analysis
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}