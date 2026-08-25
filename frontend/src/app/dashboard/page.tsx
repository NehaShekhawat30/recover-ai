"use client";

import { useState, useEffect } from "react";
import { Briefcase, Users, CheckCircle, ShieldAlert, XCircle, Clock, Activity, ArrowLeft } from "lucide-react";
import Link from "next/link";
import { motion } from "framer-motion";

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const API_BASE = "http://127.0.0.1:8000";

interface DashboardStats {
  total_b2b: number;
  total_b2c: number;
  status_open: number;
  status_recovered: number;
  status_escalated: number;
  status_forwarded_to_p2p: number;
  status_stopped: number;
  trends?: { name: string; atRisk: number; recovered: number }[];
}

export default function AnalyticsDashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await fetch(`${API_BASE}/api/v1/cases/dashboard_stats/`);
        if (res.ok) {
          const data = await res.json();
          setStats(data);
        }
      } catch (error) {
        console.error("Failed to fetch dashboard stats", error);
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
    const interval = setInterval(fetchStats, 5000);
    return () => clearInterval(interval);
  }, []);

  if (loading && !stats) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center">
        <Activity className="w-8 h-8 animate-spin text-indigo-500" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 font-sans selection:bg-indigo-500/30 p-6 md:p-12">
      <div className="max-w-7xl mx-auto">
        <header className="flex flex-col md:flex-row justify-between items-start md:items-center mb-12 border-b border-white/10 pb-8 gap-6">
          <div>
            <Link href="/" className="inline-flex items-center text-sm text-indigo-400 hover:text-indigo-300 mb-4 transition-colors">
              <ArrowLeft className="w-4 h-4 mr-2" />
              Back to Main Agent
            </Link>
            <h1 className="text-3xl font-bold tracking-tight bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
              Portfolio Analytics
            </h1>
            <p className="text-slate-400 text-sm mt-1">B2B vs B2C Breakdown & Case Status Distribution</p>
          </div>
        </header>

        {/* Customer Type Breakdown */}
        <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
          <Briefcase className="w-5 h-5 text-indigo-400" />
          Customer Segments
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-12">
          <SegmentCard 
            title="B2B Cases" 
            value={stats?.total_b2b || 0} 
            icon={<Briefcase className="w-6 h-6 text-amber-400" />}
            gradient="from-amber-500/10 to-transparent border-amber-500/20"
          />
          <SegmentCard 
            title="B2C Cases" 
            value={stats?.total_b2c || 0} 
            icon={<Users className="w-6 h-6 text-blue-400" />}
            gradient="from-blue-500/10 to-transparent border-blue-500/20"
          />
        </div>

        {/* Trend Visualizer */}
        {stats?.trends && stats.trends.length > 0 && (
          <div className="mb-12 bg-slate-900/80 backdrop-blur-xl border border-white/10 p-6 md:p-8 rounded-3xl">
            <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
              <Activity className="w-5 h-5 text-indigo-400" />
              Monthly Recovery Trend
            </h2>
            <div className="h-[400px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={stats.trends}
                  margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
                  <XAxis dataKey="name" stroke="#94a3b8" />
                  <YAxis stroke="#94a3b8" tickFormatter={(value) => `$${value}`} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#f8fafc' }}
                    itemStyle={{ color: '#f8fafc' }}
                    formatter={(value: number) => [`$${value.toFixed(2)}`, undefined]}
                  />
                  <Legend wrapperStyle={{ paddingTop: '20px' }} />
                  <Bar dataKey="atRisk" name="Revenue at Risk" fill="#ef4444" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="recovered" name="Revenue Recovered" fill="#10b981" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* Status Pipeline */}
        <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
          <Activity className="w-5 h-5 text-indigo-400" />
          Recovery Pipeline Status
        </h2>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          <StatusCard 
            title="Still At Risk" 
            value={stats?.status_open || 0}
            icon={<Clock className="w-5 h-5 text-slate-400" />}
            color="border-slate-500/30 bg-slate-500/10"
          />
          <StatusCard 
            title="Recovered" 
            value={stats?.status_recovered || 0}
            icon={<CheckCircle className="w-5 h-5 text-emerald-400" />}
            color="border-emerald-500/30 bg-emerald-500/10"
          />
          <StatusCard 
            title="Escalated" 
            value={stats?.status_escalated || 0}
            icon={<ShieldAlert className="w-5 h-5 text-rose-400" />}
            color="border-rose-500/30 bg-rose-500/10"
          />
          <StatusCard 
            title="Forwarded to P2P" 
            value={stats?.status_forwarded_to_p2p || 0}
            icon={<Users className="w-5 h-5 text-teal-400" />}
            color="border-teal-500/30 bg-teal-500/10"
          />
          <StatusCard 
            title="Stopped" 
            value={stats?.status_stopped || 0}
            icon={<XCircle className="w-5 h-5 text-orange-400" />}
            color="border-orange-500/30 bg-orange-500/10"
          />
        </div>
      </div>
    </div>
  );
}

function SegmentCard({ title, value, icon, gradient }: { title: string, value: number, icon: React.ReactNode, gradient: string }) {
  return (
    <motion.div 
      whileHover={{ y: -2 }}
      className={`p-8 rounded-3xl border bg-gradient-to-br bg-slate-900/80 backdrop-blur-xl flex items-center justify-between ${gradient} relative overflow-hidden`}
    >
      <div className="relative z-10">
        <h3 className="text-slate-400 font-medium text-lg mb-2">{title}</h3>
        <div className="text-5xl font-bold tracking-tight text-white">{value}</div>
      </div>
      <div className="p-4 bg-white/5 rounded-2xl relative z-10">
        {icon}
      </div>
    </motion.div>
  );
}

function StatusCard({ title, value, icon, color }: { title: string, value: number, icon: React.ReactNode, color: string }) {
  return (
    <div className={`p-6 rounded-2xl border ${color} relative overflow-hidden flex flex-col justify-between h-32`}>
      <div className="flex justify-between items-start">
        <h3 className="text-slate-300 font-medium text-sm leading-tight max-w-[70%]">{title}</h3>
        <div className="opacity-80">{icon}</div>
      </div>
      <div className="text-3xl font-bold tracking-tight mt-auto">{value}</div>
    </div>
  );
}
