"use client";

import { useState, useEffect } from "react";
import { ShieldCheck } from "lucide-react";
import Shell from "@/components/Shell";

const API_BASE = "http://127.0.0.1:8000";

interface Guardrail {
  name: string;
  description: string;
}

export default function GuardrailsPage() {
  const [guardrails, setGuardrails] = useState<Guardrail[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchGuardrails = async () => {
      try {
        const res = await fetch(`${API_BASE}/guardrails/config`);
        setGuardrails(await res.json());
      } catch (error) {
        console.error("Failed to fetch guardrails data", error);
      } finally {
        setLoading(false);
      }
    };
    fetchGuardrails();
  }, []);

  return (
    <Shell>
      <div className="p-8 max-w-7xl mx-auto">
        <h2 className="text-xs uppercase tracking-wide text-zinc-500 mb-6">Active Guardrails</h2>
        
        {loading ? (
          <div className="text-sm text-zinc-500">Loading guardrails...</div>
        ) : (
          <div className="divide-y divide-white/10">
            {guardrails.map((guardrail, idx) => (
              <div key={idx} className="py-4 flex gap-4 items-start">
                <ShieldCheck className="w-5 h-5 text-indigo-400 shrink-0 mt-0.5" />
                <div>
                  <h3 className="text-sm text-zinc-100 font-medium">{guardrail.name}</h3>
                  <p className="text-xs text-zinc-500 mt-1">{guardrail.description}</p>
                </div>
              </div>
            ))}
            
            {guardrails.length === 0 && (
              <div className="py-4 text-sm text-zinc-500">
                No active guardrails found.
              </div>
            )}
          </div>
        )}
      </div>
    </Shell>
  );
}
