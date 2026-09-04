"use client";

import { useState, useEffect } from "react";
import { ShieldAlert, RefreshCw, X, MessageSquare, Mail, PhoneCall, Activity, TrendingUp } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import Shell from "@/components/Shell";
import { ActionBadge } from "@/components/ActionBadge";
import { AuditModal } from "@/components/AuditModal";

const API_BASE = "http://127.0.0.1:8000";

export default function Dashboard() {
  const [metrics, setMetrics] = useState({ revenue_at_risk: 0, revenue_recovered: 0, recovery_rate: 0, actions_taken: 0 });
  const [feed, setFeed] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [provider, setProvider] = useState("unknown");
  
  const [selectedSub, setSelectedSub] = useState<string | null>(null);
  const [auditTrail, setAuditTrail] = useState<any[]>([]);
  const [loadingAudit, setLoadingAudit] = useState(false);
  const [simulatingReply, setSimulatingReply] = useState<string | null>(null);
  const [replyText, setReplyText] = useState("");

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

  useEffect(() => {
    const handleOpenAudit = (e: CustomEvent) => {
      openAudit(e.detail);
    };
    window.addEventListener("openAudit", handleOpenAudit as EventListener);
    return () => window.removeEventListener("openAudit", handleOpenAudit as EventListener);
  }, []);

  const runBatch = async () => {
    setRunning(true);
    try {
      await fetch(`${API_BASE}/run-batch`, { method: "POST" });
      await fetchData(); 
    } catch (e) {
      console.error("Batch failed", e);
    } finally {
      setRunning(false);
    }
  };

  const openAudit = (id: string) => {
    setSelectedSub(id);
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
      fetchData(); 
    } catch (e) {
      console.error("Failed to simulate reply", e);
    }
  };

  return (
    <Shell runBatch={runBatch} running={running}>
      <div className="p-8 max-w-7xl mx-auto space-y-6">
        
        {provider === "fallback_heuristic" && (
          <div className="bg-amber-500/10 border border-amber-500/20 px-4 py-2 rounded-md flex items-center gap-2 text-amber-500 text-sm font-medium">
            <ShieldAlert className="w-4 h-4" />
            No live LLM key configured — recovery decisions are running on the rule-based fallback.
          </div>
        )}

        {/* Metrics Grid */}
        <div className="grid grid-cols-4 border border-white/10 rounded-md divide-x divide-white/10 bg-zinc-950">
          <MetricCell title="Revenue at Risk" value={`₹${metrics.revenue_at_risk.toLocaleString()}`} />
          <MetricCell title="Revenue Recovered" value={`₹${metrics.revenue_recovered.toLocaleString()}`} />
          <MetricCell title="Recovery Rate" value={`${(metrics.recovery_rate * 100).toFixed(1)}%`} />
          <MetricCell title="Actions Taken" value={metrics.actions_taken} />
        </div>

        {/* Guardrails Strip */}
        <div className="flex items-center gap-3 px-4 py-3 border border-white/10 rounded-md bg-zinc-950 text-sm text-zinc-400">
          <ShieldAlert className="w-4 h-4 text-zinc-500" />
          <span className="text-zinc-300 font-medium mr-2">Active guardrails</span>
          <div className="flex items-center gap-3 flex-wrap">
            <span>Max 3 attempts per 7 days</span>
            <span>&middot;</span>
            <span>9 AM - 9 PM Local Time Contact</span>
            <span>&middot;</span>
            <span>Immediate Opt-Out Stop</span>
            <span>&middot;</span>
            <span>Escalate {'>'} ₹5k MRR or High Risk</span>
          </div>
        </div>

        {/* Activity Feed Table */}
        <div className="border border-white/10 rounded-md bg-zinc-950 overflow-hidden">
          <div className="grid grid-cols-[80px_220px_180px_100px_1fr_100px] gap-4 p-4 border-b border-white/10 text-xs uppercase tracking-wide text-zinc-500">
            <div>Time</div>
            <div>Customer</div>
            <div>Action</div>
            <div>Plan</div>
            <div>Rationale</div>
            <div className="text-right">Actions</div>
          </div>
          
          <div className="divide-y divide-white/10 max-h-[60vh] overflow-y-auto custom-scrollbar">
            {feed.length === 0 && !loading && (
              <div className="p-8 text-center text-sm text-zinc-500">
                No recent agent activity. Click 'Run Batch Recovery' to start.
              </div>
            )}
            
            {feed.map((item) => (
              <div 
                key={item.id} 
                onClick={() => openAudit(item.sub_id)}
                className="grid grid-cols-[80px_220px_180px_100px_1fr_100px] gap-4 p-4 items-center hover:bg-white/5 transition-colors cursor-pointer group text-sm"
              >
                <div className="text-zinc-500">
                  {new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </div>
                
                <div className="flex items-center gap-2 truncate">
                  <span className="font-medium text-zinc-100 truncate">{item.customer_name}</span>
                  <span className={`px-1.5 py-0.5 rounded-sm text-[10px] font-medium border ${
                    item.customer_type === "B2B" 
                      ? "bg-amber-500/10 text-amber-500 border-amber-500/20" 
                      : "bg-white/5 text-zinc-400 border-white/10"
                  }`}>
                    {item.customer_type}
                  </span>
                </div>
                
                <div className="truncate">
                  <ActionBadge action={item.action} />
                </div>
                
                <div className="text-zinc-400 capitalize">
                  {item.plan}
                </div>
                
                <div className="text-zinc-400 truncate">
                  {item.rationale}
                </div>
                
                <div className="text-right opacity-0 group-hover:opacity-100 transition-opacity">
                  <button 
                    onClick={(e) => { e.stopPropagation(); setSimulatingReply(item.sub_id); }}
                    className="text-xs text-indigo-400 hover:text-indigo-300 font-medium px-2 py-1"
                  >
                    Simulate
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Simulate Reply Modal */}
      <AnimatePresence>
        {simulatingReply && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
            <motion.div 
              initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.15 }}
              className="fixed inset-0 bg-black/60" onClick={() => setSimulatingReply(null)}
            />
            <div className="relative bg-zinc-900 border border-white/10 rounded-lg w-full max-w-lg p-6 shadow-xl z-10">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-lg font-medium text-zinc-100">Simulate Customer Reply</h3>
                <button onClick={() => setSimulatingReply(null)} className="text-zinc-500 hover:text-zinc-300 transition-colors">
                  <X className="w-4 h-4" />
                </button>
              </div>
              <form onSubmit={handleSimulateReply}>
                <textarea
                  value={replyText}
                  onChange={(e) => setReplyText(e.target.value)}
                  placeholder="e.g., I lost my job, please stop..."
                  className="w-full h-32 bg-zinc-950 border border-white/10 rounded-md p-3 text-sm text-zinc-100 focus:outline-none focus:border-indigo-500 transition-colors mb-6 resize-none placeholder:text-zinc-600"
                  autoFocus
                />
                <div className="flex justify-end gap-3">
                  <button type="button" onClick={() => setSimulatingReply(null)} className="px-4 py-2 rounded-md bg-transparent border border-white/10 text-zinc-300 text-sm font-medium hover:bg-white/5">Cancel</button>
                  <button type="submit" disabled={!replyText} className="px-4 py-2 rounded-md bg-indigo-500 text-white text-sm font-medium hover:bg-indigo-400 disabled:opacity-50">Send Reply</button>
                </div>
              </form>
            </div>
          </div>
        )}
      </AnimatePresence>

      {/* Audit Modal */}
      <AuditModal 
        selectedSub={selectedSub} 
        onClose={() => setSelectedSub(null)} 
      />
    </Shell>
  );
}

function MetricCell({ title, value }: { title: string, value: string | number }) {
  return (
    <div className="p-6">
      <h3 className="text-xs uppercase tracking-wide text-zinc-500 mb-2">{title}</h3>
      <div className="text-2xl font-semibold text-zinc-100">{value}</div>
    </div>
  );
}
