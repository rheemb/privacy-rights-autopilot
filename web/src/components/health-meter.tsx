import { cn } from "@/lib/utils";

export function HealthMeter({
  score,
  className,
  compact = false,
}: {
  score: number | null;
  className?: string;
  compact?: boolean;
}) {
  if (score === null) {
    return <span className="text-xs text-slate-500">Not audited</span>;
  }
  const clamped = Math.max(0, Math.min(100, score));
  const color = clamped >= 70 ? "bg-emerald-600" : clamped >= 40 ? "bg-amber-500" : "bg-red-500";
  return (
    <div className={cn("flex items-center gap-2", className)}>
      <div className={cn("overflow-hidden rounded-full bg-slate-200", compact ? "h-1.5 w-16" : "h-2 w-24")}>
        <div className={cn("h-full rounded-full", color)} style={{ width: `${clamped}%` }} />
      </div>
      <span className="text-xs font-medium text-slate-700">{clamped}/100</span>
    </div>
  );
}
