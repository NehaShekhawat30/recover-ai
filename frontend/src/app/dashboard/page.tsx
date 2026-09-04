"use client";

import { useState, useEffect } from "react";
import { Activity } from "lucide-react";
import Shell from "@/components/Shell";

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
      <Shell>
        <div className="h-full flex items-center justify-center">
          <Activity className="w-6 h-6 animate-spin text-zinc-500" />
        </div>
      </Shell>
    );
  }

  return (
    <Shell>
      <div className="p-8 max-w-5xl mx-auto space-y-8">
        
        {/* Customer Segments Strip */}
        <div>
          <h2 className="text-sm font-medium text-zinc-100 mb-3">Customer Segments</h2>
          <div className="grid grid-cols-2 border border-white/10 rounded-md divide-x divide-white/10 bg-zinc-950">
            <MetricCell title="B2B Cases" value={stats?.total_b2b || 0} />
            <MetricCell title="B2C Cases" value={stats?.total_b2c || 0} />
          </div>
        </div>

        {/* Recovery Pipeline Status Strip */}
        <div>
          <h2 className="text-sm font-medium text-zinc-100 mb-3">Pipeline Status</h2>
          <div className="flex items-center gap-6 px-4 py-3 border border-white/10 rounded-md bg-zinc-950 text-sm">
            <StatusBadge label="Still At Risk" count={stats?.status_open || 0} colorClass="bg-zinc-500" />
            <span className="text-zinc-600">&middot;</span>
            <StatusBadge label="Recovered" count={stats?.status_recovered || 0} colorClass="bg-emerald-500" />
            <span className="text-zinc-600">&middot;</span>
            <StatusBadge label="Escalated" count={stats?.status_escalated || 0} colorClass="bg-rose-500" />
            <span className="text-zinc-600">&middot;</span>
            <StatusBadge label="Forwarded to P2P" count={stats?.status_forwarded_to_p2p || 0} colorClass="bg-teal-500" />
            <span className="text-zinc-600">&middot;</span>
            <StatusBadge label="Stopped" count={stats?.status_stopped || 0} colorClass="bg-orange-500" />
          </div>
        </div>

        {/* Trend Visualizer */}
        {stats?.trends && stats.trends.length > 0 && (
          <div>
            <h2 className="text-sm font-medium text-zinc-100 mb-3">Monthly Recovery Trend</h2>
            <div className="bg-zinc-950 border border-white/10 p-6 rounded-md">
              <div className="h-[350px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={stats.trends}
                    margin={{ top: 20, right: 0, left: -20, bottom: 0 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" vertical={false} />
                    <XAxis 
                      dataKey="name" 
                      stroke="#a1a1aa" 
                      tick={{ fill: '#a1a1aa', fontSize: 12 }} 
                      axisLine={false} 
                      tickLine={false} 
                      dy={10}
                    />
                    <YAxis 
                      stroke="#a1a1aa" 
                      tickFormatter={(value) => `$${value}`} 
                      tick={{ fill: '#a1a1aa', fontSize: 12 }}
                      axisLine={false}
                      tickLine={false}
                    />
                    <Tooltip 
                      contentStyle={{ backgroundColor: '#18181b', borderColor: 'rgba(255,255,255,0.1)', borderRadius: '6px', color: '#f4f4f5', boxShadow: 'none' }}
                      itemStyle={{ color: '#f4f4f5', fontSize: '13px' }}
                      labelStyle={{ color: '#a1a1aa', fontSize: '12px', marginBottom: '4px' }}
                      formatter={(value: number) => [`$${value.toFixed(2)}`, undefined]}
                      cursor={{ fill: 'rgba(255,255,255,0.05)' }}
                    />
                    <Legend 
                      wrapperStyle={{ paddingTop: '20px', fontSize: '13px', color: '#a1a1aa' }} 
                      iconType="circle" 
                      iconSize={8} 
                    />
                    <Bar dataKey="atRisk" name="Revenue at Risk" fill="#52525b" radius={[2, 2, 0, 0]} />
                    <Bar dataKey="recovered" name="Revenue Recovered" fill="#818cf8" radius={[2, 2, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}
      </div>
    </Shell>
  );
}

function MetricCell({ title, value }: { title: string, value: string | number }) {
  return (
    <div className="p-5">
      <h3 className="text-xs uppercase tracking-wide text-zinc-500 mb-1">{title}</h3>
      <div className="text-2xl font-semibold text-zinc-100">{value}</div>
    </div>
  );
}

function StatusBadge({ label, count, colorClass }: { label: string, count: number, colorClass: string }) {
  return (
    <div className="flex items-center gap-2">
      <div className={`w-1.5 h-1.5 rounded-full ${colorClass}`} />
      <span className="text-zinc-400">{label}</span>
      <span className="text-zinc-100 font-medium">{count}</span>
    </div>
  );
}
