"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { Download, Search } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { HealthMeter } from "@/components/health-meter";
import { mockBrokers, mockSummary, type BrokerRow, type RegistrySummary } from "@/lib/mock-data";

const STATUS_OPTIONS = [
  { value: "", label: "All statuses" },
  { value: "homepage_only", label: "Rights link is homepage" },
  { value: "broken", label: "Broken rights link" },
  { value: "email_mismatch", label: "Email domain mismatch" },
  { value: "high_denial", label: "High self-reported denial" },
  { value: "slow", label: "Slow self-reported response" },
  { value: "not_checked", label: "Not audited yet" },
];

const CATEGORY_LABELS: Record<string, string> = {
  minors: "Minors' data",
  geolocation: "Precise geolocation",
  biometric: "Biometric data",
  gov_id: "Government IDs",
  logins: "Account logins",
  reproductive_health: "Reproductive health",
};

const SOLD_LABELS: Record<string, string> = {
  foreign_actor: "Foreign actor",
  federal_gov: "Federal government",
  state_govs: "State governments",
  law_enforcement: "Law enforcement",
  genai: "GenAI developer",
};

function pct(value: number | null | undefined) {
  if (value === null || value === undefined) return "—";
  return `${Math.round(value * 100)}%`;
}

function RightsStatusBadge({ status }: { status: number | null }) {
  if (status === null) return <Badge variant="neutral">Not audited</Badge>;
  if (status === 200) return <Badge variant="verified">Live (200)</Badge>;
  return <Badge variant="broken">{status}</Badge>;
}

export function RegistryExplorer() {
  const [items, setItems] = useState<BrokerRow[]>([]);
  const [summary, setSummary] = useState<RegistrySummary>(mockSummary);
  const [loading, setLoading] = useState(true);
  const [fallback, setFallback] = useState(false);
  const [q, setQ] = useState("");
  const [status, setStatus] = useState("");
  const [category, setCategory] = useState("");
  const [soldTo, setSoldTo] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [listRes, sumRes] = await Promise.all([
          fetch("/api/registry?limit=625"),
          fetch("/api/registry/summary"),
        ]);
        if (!listRes.ok || !sumRes.ok) throw new Error("API unavailable");
        const list = await listRes.json();
        const sum = await sumRes.json();
        if (cancelled) return;
        setItems(Array.isArray(list.items) ? list.items : []);
        setSummary(sum);
      } catch {
        if (cancelled) return;
        setItems(mockBrokers);
        setSummary(mockSummary);
        setFallback(true);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, []);

  const filtered = useMemo(() => {
    const query = q.trim().toLowerCase();
    return items.filter((b) => {
      if (query) {
        const hay = [b.name, b.dba, b.website, b.email, b.city, b.state].filter(Boolean).join(" ").toLowerCase();
        if (!hay.includes(query)) return false;
      }
      if (category && !b.categories.includes(CATEGORY_LABELS[category])) return false;
      if (soldTo && !b.sold_to.includes(SOLD_LABELS[soldTo])) return false;
      if (status === "homepage_only" && !b.rights_is_homepage) return false;
      if (status === "broken" && !(b.rights_status !== null && b.rights_status !== 200)) return false;
      if (status === "email_mismatch" && !b.email_domain_mismatch) return false;
      if (status === "not_checked" && b.rights_status !== null) return false;
      if (
        status === "high_denial" &&
        !(
          b.metrics.delete_total !== null &&
          b.metrics.delete_total >= 50 &&
          b.metrics.denial_rate !== null &&
          b.metrics.denial_rate > 0.5
        )
      ) {
        return false;
      }
      if (status === "slow" && !(b.metrics.delete_median_days !== null && b.metrics.delete_median_days > 45)) {
        return false;
      }
      return true;
    });
  }, [items, q, status, category, soldTo]);

  function exportCsv() {
    const headers = [
      "Broker",
      "Website",
      "Rights URL",
      "Rights status",
      "Publishing health",
      "Fulfillment rate",
      "Denial rate",
      "Median days",
      "Delete requests",
    ];
    const rows = filtered.map((b) => [
      b.name,
      b.website ?? "",
      b.rights_url ?? "",
      b.rights_status ?? "",
      b.publishing_health?.total ?? "",
      b.metrics.fulfillment_rate ?? "",
      b.metrics.denial_rate ?? "",
      b.metrics.delete_median_days ?? "",
      b.metrics.delete_total ?? "",
    ]);
    const csv = [headers, ...rows]
      .map((row) => row.map((value) => `"${String(value).replace(/"/g, '""')}"`).join(","))
      .join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "ca-data-broker-publishing-index.csv";
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="space-y-6">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {[
          { label: "Registered brokers", value: summary.total_brokers, note: "2026 CPPA registry" },
          { label: "Rights link is homepage", value: summary.rights_urls_homepage, note: "not a dedicated rights page" },
          { label: "High self-reported denial", value: summary.high_denial_brokers, note: "≥50 delete requests, >50% denied" },
          { label: "Slow self-reported response", value: summary.slow_response_brokers, note: "median >45 days" },
        ].map((stat) => (
          <Card key={stat.label}>
            <CardContent className="p-4">
              <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{stat.label}</p>
              <p className="mt-1 text-2xl font-semibold text-slate-900">{stat.value}</p>
              <p className="mt-0.5 text-xs text-slate-500">{stat.note}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {fallback && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-900">
          Registry API is not reachable right now — showing sample data. Start the FastAPI server on port 8000 to load
          the live 625-broker dataset.
        </div>
      )}

      <Card>
        <CardHeader className="gap-3 pb-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <CardTitle>Publishing index</CardTitle>
            <Button variant="outline" size="sm" onClick={exportCsv}>
              <Download className="h-4 w-4" /> Export CSV
            </Button>
          </div>
          <div className="grid gap-2 md:grid-cols-[1.4fr_1fr_1fr_1fr]">
            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <Input
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder="Search broker, website, email, city…"
                className="pl-9"
              />
            </div>
            <Select value={status} onChange={(e) => setStatus(e.target.value)}>
              {STATUS_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </Select>
            <Select value={category} onChange={(e) => setCategory(e.target.value)}>
              <option value="">All data categories</option>
              {Object.entries(CATEGORY_LABELS).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </Select>
            <Select value={soldTo} onChange={(e) => setSoldTo(e.target.value)}>
              <option value="">All sold-to</option>
              {Object.entries(SOLD_LABELS).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </Select>
          </div>
        </CardHeader>
        <CardContent>
          <p className="mb-3 text-xs text-slate-500">
            Showing {filtered.length} of {items.length} brokers
            {summary.audited_brokers > 0 ? ` · ${summary.audited_brokers} live-checked` : " · live link checks pending"}
          </p>
          {loading ? (
            <div className="space-y-2">
              {[1, 2, 3, 4, 5].map((i) => (
                <div key={i} className="h-12 animate-pulse rounded-lg bg-slate-100" />
              ))}
            </div>
          ) : filtered.length === 0 ? (
            <div className="rounded-lg border border-dashed border-slate-300 p-8 text-center text-sm text-slate-500">
              No brokers match these filters.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[820px] border-collapse text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-500">
                    <th className="py-2 pr-4 font-medium">Broker</th>
                    <th className="py-2 pr-4 font-medium">Rights URL</th>
                    <th className="py-2 pr-4 font-medium">Health</th>
                    <th className="py-2 pr-4 font-medium">Fulfilled</th>
                    <th className="py-2 pr-4 font-medium">Denied</th>
                    <th className="py-2 font-medium">Median days</th>
                  </tr>
                </thead>
                <tbody>
                  {filtered.map((b) => (
                    <tr key={b.broker_id} className="border-b border-slate-100 align-top hover:bg-slate-50">
                      <td className="py-3 pr-4">
                        <Link href={`/registry/${encodeURIComponent(b.broker_id)}`} className="font-medium text-slate-900 hover:text-blue-700 hover:underline">
                          {b.name}
                        </Link>
                        <div className="mt-0.5 flex flex-wrap items-center gap-1.5 text-xs text-slate-500">
                          {b.website_domain && <span className="font-mono">{b.website_domain}</span>}
                          {b.rights_is_homepage && <Badge variant="indicator">homepage only</Badge>}
                          {b.email_domain_mismatch && <Badge variant="indicator">email mismatch</Badge>}
                        </div>
                      </td>
                      <td className="py-3 pr-4">
                        <RightsStatusBadge status={b.rights_status} />
                        {b.rights_url && (
                          <div className="mt-1 max-w-[240px] truncate font-mono text-xs text-slate-500" title={b.rights_url}>
                            {b.rights_url}
                          </div>
                        )}
                      </td>
                      <td className="py-3 pr-4">
                        <HealthMeter score={b.publishing_health?.total ?? null} />
                      </td>
                      <td className="py-3 pr-4 text-slate-700">{pct(b.metrics.fulfillment_rate)}</td>
                      <td className="py-3 pr-4 text-slate-700">{pct(b.metrics.denial_rate)}</td>
                      <td className="py-3 text-slate-700">
                        {b.metrics.delete_median_days === null ? "—" : `${b.metrics.delete_median_days}d`}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <p className="mt-4 text-xs leading-5 text-slate-500">
            Publishing health is a factual link-health and completeness heuristic (0–100), not a legal compliance
            verdict. Fulfillment, denial, and response-day figures are self-reported in the CPPA registry and are not
            independently verified. Absence from the registry does not by itself mean non-compliance.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
