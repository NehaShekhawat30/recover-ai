"use client";

import React, { useState, useEffect, useRef } from "react";
import { Search, Sparkles, RefreshCw } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

const API_BASE = "http://127.0.0.1:8000";

interface CommandPaletteProps {
  open: boolean;
  setOpen: (open: boolean) => void;
}

export default function CommandPalette({ open, setOpen }: CommandPaletteProps) {
  const [query, setQuery] = useState("");
  const [querying, setQuerying] = useState(false);
  const [agentAnswer, setAgentAnswer] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (open) {
      setTimeout(() => inputRef.current?.focus(), 10);
    } else {
      setQuery("");
      setAgentAnswer(null);
    }
  }, [open]);

  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    if (open) window.addEventListener("keydown", handleEscape);
    return () => window.removeEventListener("keydown", handleEscape);
  }, [open, setOpen]);

  const isQuestion = /^(why|how|what|when|where|who|can|is|does)\b/i.test(query.trim());

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    if (isQuestion) {
      setQuerying(true);
      try {
        const res = await fetch(`${API_BASE}/query`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ query }),
        });
        const data = await res.json();
        setAgentAnswer(data.answer);
      } catch (error) {
        setAgentAnswer("Failed to connect to the agent.");
      } finally {
        setQuerying(false);
      }
    } else {
      // Simulate searching for subscription
      // For now, we'll just show a "hit enter to view audit" prompt or redirect
      // In a real app, this might navigate or trigger openAudit
      window.dispatchEvent(new CustomEvent("openAudit", { detail: query.trim() }));
      setOpen(false);
    }
  };

  if (!open) return null;

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-start justify-center pt-[15vh]">
        {/* Backdrop */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.15 }}
          className="fixed inset-0 bg-black/60"
          onClick={() => setOpen(false)}
        />

        {/* Palette */}
        <motion.div
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.98 }}
          transition={{ duration: 0.15, ease: "easeOut" }}
          className="relative w-full max-w-2xl bg-zinc-900 border border-white/10 rounded-lg shadow-2xl overflow-hidden flex flex-col max-h-[70vh]"
        >
          <form onSubmit={handleSubmit} className="relative border-b border-white/10">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-zinc-500" />
            <input
              ref={inputRef}
              type="text"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setAgentAnswer(null);
              }}
              placeholder="Search subscriptions or ask the agent..."
              className="w-full bg-transparent border-none py-4 pl-12 pr-4 text-zinc-100 placeholder:text-zinc-500 focus:outline-none focus:ring-0 text-sm"
            />
            {querying && (
              <RefreshCw className="absolute right-4 top-1/2 -translate-y-1/2 w-4 h-4 text-zinc-500 animate-spin" />
            )}
          </form>

          <div className="flex-1 overflow-y-auto p-2 custom-scrollbar">
            {isQuestion && query.length > 2 && (
              <div className="p-2 mb-2">
                <div className="text-xs uppercase tracking-wide text-zinc-500 mb-2 px-2">Ask Agent</div>
                <button
                  onClick={handleSubmit}
                  className="w-full flex items-center gap-3 px-3 py-2 text-left hover:bg-white/5 rounded-md transition-colors"
                >
                  <Sparkles className="w-4 h-4 text-indigo-400" />
                  <span className="text-sm text-zinc-100">{query}</span>
                </button>

                {agentAnswer && (
                  <div className="mt-4 mx-2 p-4 bg-indigo-500/5 border-l-2 border-indigo-400 rounded-r-md text-sm text-zinc-300 leading-relaxed">
                    {agentAnswer}
                  </div>
                )}
              </div>
            )}

            {!isQuestion && query.length > 0 && (
              <div className="p-2">
                <div className="text-xs uppercase tracking-wide text-zinc-500 mb-2 px-2">Search Subscriptions</div>
                <button
                  onClick={handleSubmit}
                  className="w-full flex items-center justify-between px-3 py-2 text-left hover:bg-white/5 rounded-md transition-colors"
                >
                  <div className="flex items-center gap-3">
                    <Search className="w-4 h-4 text-zinc-500" />
                    <span className="text-sm text-zinc-100">Find ID: "{query}"</span>
                  </div>
                  <span className="text-xs text-zinc-500">Press Enter</span>
                </button>
              </div>
            )}

            {query.length === 0 && (
              <div className="p-8 text-center text-sm text-zinc-500">
                Type a question (why, how, what) or enter a subscription ID.
              </div>
            )}
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
