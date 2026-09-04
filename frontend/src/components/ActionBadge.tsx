import { ShieldAlert, RefreshCw, X, MessageSquare, Mail, PhoneCall, Activity } from "lucide-react";

export function ActionBadge({ action }: { action: string }) {
  const styles: any = {
    smart_retry: "text-blue-400",
    nudge: "text-purple-400",
    whatsapp_nudge: "text-emerald-400",
    sms_nudge: "text-cyan-400",
    email_nudge: "text-fuchsia-400",
    voice_call: "text-amber-400",
    draft_finance_email: "text-indigo-400",
    escalate_to_am: "text-rose-400",
    escalate: "text-rose-400",
    stop: "text-zinc-400",
    promise_to_pay: "text-teal-400",
  };
  
  const bgColors: any = {
    smart_retry: "bg-blue-400",
    nudge: "bg-purple-400",
    whatsapp_nudge: "bg-emerald-400",
    sms_nudge: "bg-cyan-400",
    email_nudge: "bg-fuchsia-400",
    voice_call: "bg-amber-400",
    draft_finance_email: "bg-indigo-400",
    escalate_to_am: "bg-rose-400",
    escalate: "bg-rose-400",
    stop: "bg-zinc-400",
    promise_to_pay: "bg-teal-400",
  };
  
  const icons: any = {
    smart_retry: <RefreshCw className="w-3.5 h-3.5" />,
    nudge: <Mail className="w-3.5 h-3.5" />,
    whatsapp_nudge: <MessageSquare className="w-3.5 h-3.5" />,
    sms_nudge: <MessageSquare className="w-3.5 h-3.5" />,
    email_nudge: <Mail className="w-3.5 h-3.5" />,
    voice_call: <PhoneCall className="w-3.5 h-3.5" />,
    draft_finance_email: <Mail className="w-3.5 h-3.5" />,
    escalate_to_am: <ShieldAlert className="w-3.5 h-3.5" />,
    escalate: <ShieldAlert className="w-3.5 h-3.5" />,
    stop: <X className="w-3.5 h-3.5" />,
    promise_to_pay: <Activity className="w-3.5 h-3.5" />
  };

  const colorClass = styles[action] || styles.stop;
  const bgClass = bgColors[action] || bgColors.stop;

  return (
    <div className={`flex items-center gap-2 ${colorClass} text-sm font-medium`}>
      <div className={`w-1.5 h-1.5 rounded-full ${bgClass}`} />
      <span className="flex items-center gap-1.5">
        {icons[action]}
        {action.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
      </span>
    </div>
  );
}
