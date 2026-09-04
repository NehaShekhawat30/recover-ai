import { useState, useEffect } from "react";
import { RefreshCw, X } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { ActionBadge } from "./ActionBadge";

const API_BASE = "http://127.0.0.1:8000";

export function formatInputs(inputsJson: string) {
  try {
    const data = JSON.parse(inputsJson);
    if (data.reply) {
      return (
        <div className="space-y-1.5 mt-1 text-zinc-400">
          <p><span>Reply:</span> "{data.reply}"</p>
          <p><span>Sentiment:</span> <span className="capitalize">{data.analysis.sentiment}</span></p>
          <p><span>Escalate:</span> {data.analysis.requires_escalation ? 'Yes' : 'No'}</p>
          {data.analysis.promise_to_pay_date && <p><span>PtP Date:</span> {new Date(data.analysis.promise_to_pay_date).toLocaleDateString()}</p>}
        </div>
      );
    } else if (data.diagnosis) {
      return (
        <div className="space-y-1.5 mt-1 text-zinc-400">
          <p><span>Root Cause:</span> <span className="capitalize">{data.diagnosis.root_cause?.replace(/_/g, ' ')}</span></p>
          <p><span>PoR:</span> {data.diagnosis.por_score}%</p>
          {data.decision?.discount_offered && <p><span className="text-emerald-400 font-medium">Discount Offered</span></p>}
        </div>
      );
    }
    return <pre className="text-zinc-400 whitespace-pre-wrap">{JSON.stringify(data, null, 2)}</pre>;
  } catch (e) {
    return <span className="text-zinc-400">{inputsJson}</span>;
  }
}

export function formatGuardrails(guardrailsJson: string) {
  try {
    const data = JSON.parse(guardrailsJson);
    const keys = Object.keys(data);
    if (keys.length === 0) return <p className="text-zinc-500 italic mt-1">No specific guardrails triggered.</p>;
    return (
      <ul className="space-y-1.5 mt-1">
        {keys.map(k => (
          <li key={k} className="flex items-center gap-2">
            {data[k] ? <div className="w-1.5 h-1.5 rounded-full bg-emerald-500" /> : <div className="w-1.5 h-1.5 rounded-full bg-rose-500" />}
            <span className="text-zinc-400 capitalize">{k.replace(/_/g, ' ')}</span>
          </li>
        ))}
      </ul>
    );
  } catch (e) {
    return <span className="text-zinc-400">{guardrailsJson}</span>;
  }
}

export function AuditModal({ 
  selectedSub, 
  onClose 
}: { 
  selectedSub: string | null; 
  onClose: () => void; 
}) {
  const [auditTrail, setAuditTrail] = useState<any[]>([]);
  const [loadingAudit, setLoadingAudit] = useState(false);

  useEffect(() => {
    if (selectedSub) {
      const fetchAudit = async () => {
        setLoadingAudit(true);
        try {
          const res = await fetch(`${API_BASE}/subscriptions/${selectedSub}/audit`);
          setAuditTrail(await res.json());
        } catch (e) {
          console.error("Failed to load audit", e);
        } finally {
          setLoadingAudit(false);
        }
      };
      fetchAudit();
    }
  }, [selectedSub]);

  return (
    <AnimatePresence>
      {selectedSub && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <motion.div 
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.15 }}
            className="fixed inset-0 bg-black/60" onClick={onClose}
          />
          <div className="relative bg-zinc-900 border border-white/10 rounded-lg w-full max-w-3xl max-h-[85vh] flex flex-col shadow-xl z-10">
            <div className="p-5 border-b border-white/10 flex justify-between items-center bg-zinc-900 rounded-t-lg">
              <div>
                <h3 className="text-lg font-medium text-zinc-100">Audit Trail</h3>
                <p className="text-xs text-zinc-500 mt-1 font-mono">ID: {selectedSub}</p>
              </div>
              <button onClick={onClose} className="text-zinc-500 hover:text-zinc-300 transition-colors">
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="p-6 overflow-y-auto flex-1 custom-scrollbar space-y-6">
              {loadingAudit ? (
                <div className="flex justify-center p-12"><RefreshCw className="w-5 h-5 animate-spin text-zinc-500" /></div>
              ) : (
                auditTrail.map((log, idx) => (
                  <div key={idx} className="relative pl-8 pb-8 last:pb-0">
                    {idx !== auditTrail.length - 1 && (
                      <div className="absolute left-2.5 top-6 bottom-0 w-px bg-white/10"></div>
                    )}
                    <div className="absolute left-1.5 top-1.5 w-2 h-2 rounded-full bg-indigo-400 ring-4 ring-zinc-900"></div>
                    
                    <div className="bg-zinc-950 border border-white/10 rounded-md p-4">
                      <div className="flex justify-between items-center mb-2">
                        <ActionBadge action={log.action} />
                        <span className="text-xs text-zinc-500 font-mono">{new Date(log.timestamp).toLocaleString()}</span>
                      </div>
                      <p className="text-zinc-300 text-sm mb-4">{log.rationale}</p>
                      
                      <div className="grid grid-cols-2 gap-4 text-xs">
                        <div className="bg-zinc-900 rounded border border-white/5 p-3 overflow-hidden">
                          <span className="text-zinc-500 mb-2 block uppercase tracking-wide">Agent Inputs</span>
                          {formatInputs(log.inputs)}
                        </div>
                        <div className="bg-zinc-900 rounded border border-white/5 p-3 overflow-hidden">
                          <span className="text-zinc-500 mb-2 block uppercase tracking-wide">Guardrail Checks</span>
                          {formatGuardrails(log.guardrails)}
                        </div>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}
    </AnimatePresence>
  );
}
