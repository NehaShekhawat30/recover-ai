"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Activity, BarChart2, ShieldAlert, FileText, Search, Play, RefreshCw } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

import CommandPalette from "./CommandPalette";

export default function Shell({ children, runBatch, running }: { children: React.ReactNode, runBatch?: () => void, running?: boolean }) {
  const pathname = usePathname();
  const [commandOpen, setCommandOpen] = useState(false);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        setCommandOpen((prev) => !prev);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  const navItems = [
    { name: "Agent", href: "/", icon: <Activity className="w-5 h-5" /> },
    { name: "Analytics", href: "/dashboard", icon: <BarChart2 className="w-5 h-5" /> },
    { name: "Guardrails", href: "/guardrails", icon: <ShieldAlert className="w-5 h-5" /> },
    { name: "Audit", href: "/audit", icon: <FileText className="w-5 h-5" /> },
  ];

  return (
    <div className="flex h-screen bg-zinc-950 text-zinc-100 font-sans selection:bg-indigo-500/30 overflow-hidden">
      {/* Left Icon Nav Rail */}
      <nav className="w-14 border-r border-white/10 flex flex-col items-center py-4 bg-zinc-950 z-10">
        <div className="flex flex-col gap-4 w-full px-2">
          {navItems.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.name}
                href={item.href}
                className={`relative flex justify-center items-center h-10 w-full rounded-md transition-colors group ${
                  isActive ? "text-indigo-400" : "text-zinc-500 hover:text-zinc-100 hover:bg-white/5"
                }`}
                title={item.name}
              >
                {isActive && (
                  <div className="absolute left-0 top-1/2 -translate-y-1/2 w-1 h-5 bg-indigo-500 rounded-r-full" />
                )}
                {item.icon}
              </Link>
            );
          })}
        </div>
      </nav>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Bar */}
        <header className="h-14 border-b border-white/10 flex items-center justify-between px-6 shrink-0 bg-zinc-950">
          <div className="flex items-center">
            <span className="font-semibold text-zinc-100 tracking-tight">RecoverAI</span>
          </div>

          {/* Command Bar Trigger */}
          <button
            onClick={() => setCommandOpen(true)}
            className="flex items-center gap-2 px-3 py-1.5 rounded-md border border-white/10 text-zinc-500 hover:text-zinc-100 hover:border-white/20 hover:bg-white/5 transition-colors text-sm w-64 justify-between"
          >
            <div className="flex items-center gap-2">
              <Search className="w-4 h-4" />
              <span>Search or ask the agent...</span>
            </div>
            <span className="text-[10px] uppercase border border-white/10 px-1.5 rounded bg-white/5 font-mono text-zinc-400">
              ⌘K
            </span>
          </button>

          {/* Right Action */}
          <div>
            {pathname === "/" && runBatch && (
              <button
                onClick={runBatch}
                disabled={running}
                className="flex items-center gap-2 px-4 py-1.5 rounded-md font-medium transition-colors bg-indigo-500 hover:bg-indigo-400 text-white disabled:opacity-50 text-sm"
              >
                {running ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
                {running ? "Processing Batch..." : "Run Batch Recovery"}
              </button>
            )}
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-y-auto">
          <AnimatePresence mode="wait">
            <motion.div
              key={pathname}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.15 }}
              className="h-full"
            >
              {children}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>

      <CommandPalette open={commandOpen} setOpen={setCommandOpen} />
    </div>
  );
}
