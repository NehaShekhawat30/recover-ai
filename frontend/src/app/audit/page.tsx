"use client";

import { useState, useEffect } from "react";
import Shell from "@/components/Shell";
import { ActionBadge } from "@/components/ActionBadge";
import { AuditModal } from "@/components/AuditModal";

const API_BASE = "http://127.0.0.1:8000";

export default function AuditPage() {
  const [feed, setFeed] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedSub, setSelectedSub] = useState<string | null>(null);

  const fetchData = async () => {
    try {
      const res = await fetch(`${API_BASE}/feed`);
      setFeed(await res.json());
    } catch (error) {
      console.error("Failed to fetch feed data", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <Shell>
      <div className="p-8 max-w-7xl mx-auto space-y-6">
        <h2 className="text-xs uppercase tracking-wide text-zinc-500 mb-4">Audit Logs</h2>
        
        {/* Activity Feed Table */}
        <div className="border border-white/10 rounded-md bg-zinc-950 overflow-hidden">
          <div className="grid grid-cols-[80px_220px_180px_100px_1fr] gap-4 p-4 border-b border-white/10 text-xs uppercase tracking-wide text-zinc-500">
            <div>Time</div>
            <div>Customer</div>
            <div>Action</div>
            <div>Plan</div>
            <div>Rationale</div>
          </div>
          
          <div className="divide-y divide-white/10 max-h-[80vh] overflow-y-auto custom-scrollbar">
            {feed.length === 0 && !loading && (
              <div className="p-8 text-center text-sm text-zinc-500">
                No audit logs available.
              </div>
            )}
            
            {feed.map((item) => (
              <div 
                key={item.id} 
                onClick={() => setSelectedSub(item.sub_id)}
                className="grid grid-cols-[80px_220px_180px_100px_1fr] gap-4 p-4 items-center hover:bg-white/5 transition-colors cursor-pointer text-sm"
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
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Audit Modal */}
      <AuditModal 
        selectedSub={selectedSub} 
        onClose={() => setSelectedSub(null)} 
      />
    </Shell>
  );
}
