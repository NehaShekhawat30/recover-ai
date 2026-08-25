"use client";

import { useState, useEffect } from "react";
import { Activity, ShieldAlert, Sparkles, PhoneCall, Mail, Play, TrendingUp, RefreshCw, X, MessageSquare, Search, BarChart2 } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import Link from "next/link";

const API_BASE = "http://127.0.0.1:8000";

export default function Dashboard() {
  const [metrics, setMetrics] = useState({ revenue_at_risk: 0, revenue_recovered: 0, recovery_rate: 0, actions_taken: 0 });
  const [feed, setFeed] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [query, setQuery] = useState("");
  const [queryResult, setQueryResult] = useState("");
  const [querying, setQuerying] = useState(false);
  const [provider, setProvider] = useState("unknown");
  
  const [selectedSub, setSelectedSub] = useState<string | null>(null);
  const [auditTrail, setAuditTrail] = useState<any[]>([]);
  const [loadingAudit, setLoadingAudit] = useState(false);
  const [simulatingReply, setSimulatingReply] = useState<string | null>(null);
  const [replyText, setReplyText] = useState("");
  const [searchSubId, setSearchSubId] = useState("");

  const fetchData = async () => {
    try {
      const [mRes, fRes, cRes] = await Promise.all([
        fetch(`${API_BASE}/metrics`),
        fetch(`${API_BASE}/feed`),
        fetch(`${API_BASE}/config`)
      ]);
      setMetrics(await mRes.json());
      setFeed(await fRes.json());
      const configData = await cRes.json();
      setProvider(configData.provider);
    } catch (error) {
      console.error("Failed to fetch data", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const runBatch = async () => {
    setRunning(true);
    try {
      await fetch(`${API_BASE}/run-batch`, { method: "POST" });
      await fetchData(); // Immediate refresh
    } catch (e) {
      console.error("Batch failed", e);
    } finally {
      setRunning(false);
    }
  };

  const handleQuery = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query) return;
    setQuerying(true);
    try {
      const res = await fetch(`${API_BASE}/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query })
      });
      const data = await res.json();
      setQueryResult(data.answer);
    } catch (error) {
      setQueryResult("Failed to connect to the agent.");
    } finally {
      setQuerying(false);
    }
  };

  const openAudit = async (id: string) => {
    setSelectedSub(id);
    setLoadingAudit(true);
    try {
      // Find the subscription_id from the feed since feed ID is the log ID
      // Wait, the feed doesn't currently return the subscription ID, just the log ID.
      // Let's modify the backend feed to return sub_id, or assume feed returns it.
      // Assuming feed is updated to return sub_id
      const res = await fetch(`${API_BASE}/subscriptions/${id}/audit`);
      setAuditTrail(await res.json());
    } catch (e) {
      console.error("Failed to load audit", e);
    } finally {
      setLoadingAudit(false);
    }
  };

  const handleSimulateReply = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!replyText || !simulatingReply) return;
    try {
      await fetch(`${API_BASE}/simulate-reply`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reply_text: replyText, subscription_id: simulatingReply })
      });
      setSimulatingReply(null);
      setReplyText("");
      fetchData(); // Refresh UI to show escalate/stop action
    } catch (e) {
      console.error("Failed to simulate reply", e);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 font-sans selection:bg-indigo-500/30">
      {provider === "fallback_heuristic" && (
        <div className="bg-amber-500/10 border-b border-amber-500/20 px-6 py-3 flex items-center justify-center gap-2 text-amber-200 text-sm font-medium">
          <ShieldAlert className="w-4 h-4" />
          No live LLM key configured — recovery decisions are running on the rule-based fallback.
        </div>
      )}
      
      <div className="max-w-7xl mx-auto px-6 py-12">
        {/* Header */}
        <header className="flex flex-col md:flex-row justify-between items-start md:items-center mb-12 border-b border-white/10 pb-8 gap-6">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <div className="p-2 bg-indigo-500/20 rounded-lg">
                <Sparkles className="w-6 h-6 text-indigo-400" />
              </div>
              <h1 className="text-3xl font-bold tracking-tight bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
                RecoverAI
              </h1>
            </div>
            <p className="text-slate-400 text-sm">Autonomous Accounts Receivable for SaaS</p>
          </div>
          
          <div className="flex gap-4">
            <Link 
              href="/dashboard"
              className="group relative overflow-hidden flex items-center gap-2 px-6 py-3 rounded-xl font-medium transition-all bg-slate-800 hover:bg-slate-700 text-white border border-white/10"
            >
              <BarChart2 className="w-5 h-5 text-indigo-400" />
              View Analytics
            </Link>
            
            <button
              onClick={runBatch}
            disabled={running}
            className={`group relative overflow-hidden flex items-center gap-2 px-6 py-3 rounded-xl font-medium transition-all ${
              running ? "bg-slate-800 text-slate-400 cursor-not-allowed" : "bg-indigo-600 hover:bg-indigo-500 text-white shadow-[0_0_40px_-10px_rgba(79,70,229,0.5)]"
            }`}
          >
            {running ? <RefreshCw className="w-5 h-5 animate-spin" /> : <Play className="w-5 h-5" />}
            {running ? "Processing Batch..." : "Run Batch Recovery"}
            {!running && (
              <div className="absolute inset-0 bg-white/20 translate-y-full group-hover:translate-y-0 transition-transform duration-300 ease-out rounded-xl"></div>
            )}
          </button>
          </div>
        </header>

        {/* Metrics Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          <MetricCard 
            title="Revenue at Risk" 
            value={`₹${metrics.revenue_at_risk.toLocaleString()}`} 
            icon={<ShieldAlert className="w-5 h-5 text-rose-400" />} 
          />
          <MetricCard 
            title="Revenue Recovered" 
            value={`₹${metrics.revenue_recovered.toLocaleString()}`} 
            icon={<TrendingUp className="w-5 h-5 text-emerald-400" />} 
            highlight={true}
          />
          <MetricCard 
            title="Recovery Rate" 
            value={`${(metrics.recovery_rate * 100).toFixed(1)}%`} 
            icon={<Activity className="w-5 h-5 text-blue-400" />} 
          />
          <MetricCard 
            title="Actions Taken" 
            value={metrics.actions_taken} 
            icon={<RefreshCw className="w-5 h-5 text-purple-400" />} 
          />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Feed */}
          <div className="lg:col-span-2 space-y-6">
            <h2 className="text-xl font-semibold flex items-center gap-2 border-b border-white/5 pb-4">
              <Activity className="w-5 h-5 text-indigo-400" />
              Live Agent Activity
            </h2>
            
            <div className="bg-slate-900/50 border border-white/10 rounded-2xl p-1 max-h-[600px] overflow-y-auto custom-scrollbar relative">
              <AnimatePresence>
                {feed.map((item, idx) => (
                  <motion.div 
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: idx * 0.05 }}
                    key={item.id} 
                    className="p-5 border-b border-white/5 last:border-0 hover:bg-white/[0.02] transition-colors group cursor-pointer"
                    onClick={() => openAudit(item.sub_id)}
                  >
                    <div className="flex justify-between items-start mb-3">
                      <div className="flex items-center gap-3">
                        <ActionBadge action={item.action} />
                        <div>
                          <span className="font-medium">{item.customer_name}</span>
                          <span className="text-slate-500 text-sm ml-2">({item.plan} Plan)</span>
                          {item.customer_type === "B2B" ? (
                            <span className="ml-2 inline-flex items-center px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">
                              B2B
                            </span>
                          ) : (
                            <span className="ml-2 inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-slate-500/20 text-slate-400 border border-slate-500/30">
                              B2C
                            </span>
                          )}
                          {item.decision_source === "fallback_heuristic" && (
                            <span className="ml-2 inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-orange-500/10 text-orange-400 border border-orange-500/20">
                              rule-based
                            </span>
                          )}
                          {item.inputs && JSON.parse(item.inputs).diagnosis?.por_score && (
                            <span className="ml-2 inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-blue-500/10 text-blue-400 border border-blue-500/20">
                              PoR: {JSON.parse(item.inputs).diagnosis.por_score}%
                            </span>
                          )}
                          {item.inputs && JSON.parse(item.inputs).decision?.discount_offered && (
                            <span className="ml-2 inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                              Discount Offered
                            </span>
                          )}
                        </div>
                      </div>
                      <span className="text-xs text-slate-500 font-mono">
                        {new Date(item.timestamp).toLocaleTimeString()}
                      </span>
                    </div>
                    <p className="text-slate-300 text-sm leading-relaxed pl-12 border-l-2 border-white/5 ml-3">
                      {item.rationale}
                    </p>
                    <div className="flex justify-end mt-2 opacity-0 group-hover:opacity-100 transition-opacity">
                      <button 
                        onClick={(e) => { e.stopPropagation(); setSimulatingReply(item.sub_id); }}
                        className="text-xs text-indigo-400 hover:text-indigo-300 bg-indigo-500/10 px-3 py-1 rounded"
                      >
                        Simulate Reply
                      </button>
                    </div>
                  </motion.div>
                ))}
              </AnimatePresence>
              {feed.length === 0 && !loading && (
                <div className="p-12 text-center text-slate-500">
                  No recent agent activity. Click 'Run Batch Recovery' to start.
                </div>
              )}
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-8">
            {/* Guardrails Panel */}
            <div className="bg-slate-900/50 border border-white/10 rounded-2xl p-6">
              <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
                <ShieldAlert className="w-5 h-5 text-rose-400" />
                Active Guardrails
              </h2>
              <ul className="space-y-3 text-sm text-slate-300">
                <li className="flex items-center gap-2 bg-slate-950/50 p-3 rounded-lg border border-white/5">
                  <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
                  Max 3 attempts per 7 days
                </li>
                <li className="flex items-center gap-2 bg-slate-950/50 p-3 rounded-lg border border-white/5">
                  <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
                  9 AM - 9 PM Local Time Contact
                </li>
                <li className="flex items-center gap-2 bg-slate-950/50 p-3 rounded-lg border border-white/5">
                  <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
                  Immediate Opt-Out Stop
                </li>
                <li className="flex items-center gap-2 bg-slate-950/50 p-3 rounded-lg border border-white/5">
                  <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
                  Escalate {'>'} ₹5k MRR or High Risk
                </li>
              </ul>
            </div>

            {/* Search Subscription */}
            <div className="bg-slate-900/50 border border-white/10 rounded-2xl p-6 relative overflow-hidden">
              <h2 className="text-lg font-semibold mb-4 flex items-center gap-2 relative z-10">
                <Search className="w-5 h-5 text-blue-400" />
                Find Customer Subscription
              </h2>
              <form onSubmit={(e) => {
                  e.preventDefault();
                  if (searchSubId) openAudit(searchSubId);
              }} className="relative z-10">
                <div className="relative">
                  <input
                    type="text"
                    value={searchSubId}
                    onChange={(e) => setSearchSubId(e.target.value)}
                    placeholder="Enter Subscription ID..."
                    className="w-full bg-slate-950 border border-white/10 rounded-xl py-3 pl-4 pr-12 focus:outline-none focus:border-indigo-500 transition-colors text-sm"
                  />
                  <button type="submit" disabled={!searchSubId} className="absolute right-2 top-2 p-1.5 bg-blue-500/20 text-blue-400 rounded-lg hover:bg-blue-500/30 transition-colors">
                    <Search className="w-4 h-4" />
                  </button>
                </div>
              </form>
            </div>

            {/* NL Query */}
            <div className="bg-slate-900/50 border border-white/10 rounded-2xl p-6 relative overflow-hidden">
              <div className="absolute top-0 right-0 p-4 opacity-10">
                <MessageSquare className="w-24 h-24" />
              </div>
              <h2 className="text-lg font-semibold mb-4 flex items-center gap-2 relative z-10">
                <Sparkles className="w-5 h-5 text-purple-400" />
                Ask the Agent
              </h2>
              <form onSubmit={handleQuery} className="relative z-10">
                <div className="relative">
                  <input
                    type="text"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Why did revenue drop today?"
                    className="w-full bg-slate-950 border border-white/10 rounded-xl py-3 pl-4 pr-12 focus:outline-none focus:border-indigo-500 transition-colors text-sm"
                  />
                  <button type="submit" disabled={querying || !query} className="absolute right-2 top-2 p-1.5 bg-indigo-500/20 text-indigo-400 rounded-lg hover:bg-indigo-500/30 transition-colors">
                    {querying ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
                  </button>
                </div>
              </form>
              <AnimatePresence>
                {queryResult && (
                  <motion.div 
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    className="mt-4 p-4 bg-indigo-500/10 border border-indigo-500/20 rounded-xl text-sm leading-relaxed text-indigo-100"
                  >
                    {queryResult}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>
      </div>

      {/* Simulate Reply Modal */}
      <AnimatePresence>
        {simulatingReply && (
          <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
            <motion.div 
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="bg-slate-900 border border-white/10 rounded-2xl w-full max-w-lg p-6 shadow-2xl"
            >
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-xl font-semibold">Simulate Customer Reply</h3>
                <button onClick={() => setSimulatingReply(null)} className="p-2 hover:bg-white/10 rounded-full transition-colors">
                  <X className="w-5 h-5" />
                </button>
              </div>
              <form onSubmit={handleSimulateReply}>
                <textarea
                  value={replyText}
                  onChange={(e) => setReplyText(e.target.value)}
                  placeholder="e.g., I lost my job, please stop..."
                  className="w-full h-32 bg-slate-950 border border-white/10 rounded-xl p-4 text-sm focus:outline-none focus:border-indigo-500 transition-colors mb-4 resize-none"
                  autoFocus
                />
                <div className="flex justify-end gap-3">
                  <button type="button" onClick={() => setSimulatingReply(null)} className="px-4 py-2 rounded-lg bg-slate-800 text-white text-sm font-medium hover:bg-slate-700">Cancel</button>
                  <button type="submit" disabled={!replyText} className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-500 disabled:opacity-50">Send Reply</button>
                </div>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      {/* Audit Modal */}
      <AnimatePresence>
        {selectedSub && (
          <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
            <motion.div 
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="bg-slate-900 border border-white/10 rounded-2xl w-full max-w-3xl max-h-[85vh] flex flex-col shadow-2xl"
            >
              <div className="p-6 border-b border-white/10 flex justify-between items-center bg-slate-900/50">
                <div>
                  <h3 className="text-xl font-semibold">Audit Trail</h3>
                  <p className="text-sm text-slate-400 mt-1 font-mono">ID: {selectedSub}</p>
                </div>
                <button onClick={() => setSelectedSub(null)} className="p-2 hover:bg-white/10 rounded-full transition-colors">
                  <X className="w-5 h-5" />
                </button>
              </div>
              <div className="p-6 overflow-y-auto flex-1 custom-scrollbar space-y-6">
                {loadingAudit ? (
                  <div className="flex justify-center p-12"><RefreshCw className="w-6 h-6 animate-spin text-indigo-400" /></div>
                ) : (
                  auditTrail.map((log, idx) => (
                    <div key={idx} className="relative pl-8 pb-8 last:pb-0">
                      {/* Timeline Line */}
                      {idx !== auditTrail.length - 1 && (
                        <div className="absolute left-3 top-8 bottom-0 w-px bg-white/10"></div>
                      )}
                      {/* Timeline Dot */}
                      <div className="absolute left-0 top-1 w-6 h-6 rounded-full bg-slate-800 border-2 border-indigo-500 flex items-center justify-center">
                        <div className="w-2 h-2 rounded-full bg-indigo-400"></div>
                      </div>
                      
                      <div className="bg-slate-950 border border-white/5 rounded-xl p-5">
                        <div className="flex justify-between items-center mb-3">
                          <ActionBadge action={log.action} />
                          <span className="text-xs text-slate-500 font-mono">{new Date(log.timestamp).toLocaleString()}</span>
                        </div>
                        <p className="text-slate-300 text-sm mb-4 leading-relaxed">{log.rationale}</p>
                        
                        {/* Context & Guardrails Accordion simulation */}
                        <div className="grid grid-cols-2 gap-4 text-xs">
                          <div className="bg-black/30 rounded p-3 overflow-hidden">
                            <span className="text-slate-500 mb-2 block font-mono">Agent Inputs:</span>
                            {formatInputs(log.inputs)}
                          </div>
                          <div className="bg-black/30 rounded p-3 overflow-hidden">
                            <span className="text-slate-500 mb-2 block font-mono">Guardrail Checks:</span>
                            {formatGuardrails(log.guardrails)}
                          </div>
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}

function formatInputs(inputsJson: string) {
  try {
    const data = JSON.parse(inputsJson);
    if (data.reply) {
      return (
        <div className="space-y-1.5 mt-1">
          <p><span className="text-slate-400">Customer Reply:</span> "{data.reply}"</p>
          <p><span className="text-slate-400">Detected Sentiment:</span> <span className="capitalize">{data.analysis.sentiment}</span></p>
          <p><span className="text-slate-400">Escalation Required:</span> {data.analysis.requires_escalation ? 'Yes' : 'No'}</p>
          {data.analysis.promise_to_pay_date && <p><span className="text-slate-400">Promise to Pay Date:</span> {new Date(data.analysis.promise_to_pay_date).toLocaleDateString()}</p>}
        </div>
      );
    } else if (data.diagnosis) {
      return (
        <div className="space-y-1.5 mt-1">
          <p><span className="text-slate-400">Root Cause:</span> <span className="capitalize">{data.diagnosis.root_cause?.replace(/_/g, ' ')}</span> (Confidence: {(data.diagnosis.confidence * 100).toFixed(0)}%)</p>
          <p><span className="text-slate-400">Prob. of Recovery:</span> {data.diagnosis.por_score}%</p>
          <p><span className="text-slate-400">History:</span> {data.history}</p>
          {data.decision?.discount_offered && <p><span className="text-emerald-400 font-medium">★ Discount Offered to retain customer</span></p>}
        </div>
      );
    }
    return <pre className="text-slate-300 whitespace-pre-wrap">{JSON.stringify(data, null, 2)}</pre>;
  } catch (e) {
    return <span>{inputsJson}</span>;
  }
}

function formatGuardrails(guardrailsJson: string) {
  try {
    const data = JSON.parse(guardrailsJson);
    const keys = Object.keys(data);
    if (keys.length === 0) return <p className="text-slate-500 italic mt-1">No specific guardrails triggered.</p>;
    return (
      <ul className="space-y-1.5 mt-1">
        {keys.map(k => (
          <li key={k} className="flex gap-2">
            {data[k] ? <span className="text-emerald-400">✓</span> : <span className="text-rose-400">✗</span>}
            <span className="text-slate-300 capitalize">{k.replace(/_/g, ' ')}</span>
          </li>
        ))}
      </ul>
    );
  } catch (e) {
    return <span>{guardrailsJson}</span>;
  }
}

function MetricCard({ title, value, icon, highlight = false }: { title: string, value: string | number, icon: React.ReactNode, highlight?: boolean }) {
  return (
    <div className={`p-6 rounded-2xl border ${highlight ? 'bg-indigo-500/10 border-indigo-500/20' : 'bg-slate-900/50 border-white/10'} backdrop-blur-sm relative overflow-hidden group`}>
      <div className="flex justify-between items-start mb-4 relative z-10">
        <h3 className="text-slate-400 font-medium text-sm">{title}</h3>
        <div className="p-2 bg-white/5 rounded-lg">{icon}</div>
      </div>
      <div className="text-3xl font-bold tracking-tight relative z-10">{value}</div>
      {highlight && (
        <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity"></div>
      )}
    </div>
  );
}

function ActionBadge({ action }: { action: string }) {
  const styles: any = {
    smart_retry: "bg-blue-500/20 text-blue-400 border-blue-500/20",
    nudge: "bg-purple-500/20 text-purple-400 border-purple-500/20",
    whatsapp_nudge: "bg-emerald-500/20 text-emerald-400 border-emerald-500/20",
    sms_nudge: "bg-cyan-500/20 text-cyan-400 border-cyan-500/20",
    email_nudge: "bg-fuchsia-500/20 text-fuchsia-400 border-fuchsia-500/20",
    voice_call: "bg-amber-500/20 text-amber-400 border-amber-500/20",
    draft_finance_email: "bg-indigo-500/20 text-indigo-400 border-indigo-500/20",
    escalate_to_am: "bg-rose-500/20 text-rose-400 border-rose-500/20",
    escalate: "bg-rose-500/20 text-rose-400 border-rose-500/20",
    stop: "bg-slate-500/20 text-slate-400 border-slate-500/20",
    promise_to_pay: "bg-teal-500/20 text-teal-400 border-teal-500/20",
  };
  
  const icons: any = {
    smart_retry: <RefreshCw className="w-3 h-3" />,
    nudge: <Mail className="w-3 h-3" />,
    whatsapp_nudge: <MessageSquare className="w-3 h-3" />,
    sms_nudge: <MessageSquare className="w-3 h-3" />,
    email_nudge: <Mail className="w-3 h-3" />,
    voice_call: <PhoneCall className="w-3 h-3" />,
    draft_finance_email: <Mail className="w-3 h-3" />,
    escalate_to_am: <ShieldAlert className="w-3 h-3" />,
    escalate: <ShieldAlert className="w-3 h-3" />,
    stop: <X className="w-3 h-3" />,
    promise_to_pay: <Activity className="w-3 h-3" />
  };

  return (
    <span className={`flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-medium border ${styles[action] || styles.stop}`}>
      {icons[action]}
      {action.replace('_', ' ').toUpperCase()}
    </span>
  );
}
