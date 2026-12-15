import Link from "next/link";
import { ArrowLeft, ArrowRight, ExternalLink, ShieldCheck } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { HealthMeter } from "@/components/health-meter";
import type { BrokerRow } from "@/lib/mock-data";

interface BrokerCheck {
  kind: string;
  url: string | null;
  http_status: number | null;
  final_url: string | null;
  redirected: boolean;
  content_type: string | null;
  language_found: boolean;
  is_homepage: boolean;
  snippet: string | null;
  content_hash: string | null;
  checked_at: string | null;
  error: string | null;
}

interface MetricBlock {
  total?: number | null;
  whole?: number | null;
  part?: number | null;
  denied?: number | null;
  mean_days?: number | null;
  median_days?: number | null;
}

interface BrokerDetail extends BrokerRow {
  address?: string | null;
  zip_code?: string | null;
  rights_domain?: string | null;
  source_url?: string | null;
  retrieved_at?: string | null;
  metrics_json?: Record<string, MetricBlock> | null;
  checks?: BrokerCheck[];
}

const SUBSCORE_LABELS: Record<string, string> = {
  rights_url_resolves_200: "Rights URL resolves (200)",
  rights_language_found: "Rights page has opt-out / consumer-rights language",
  email_present: "Email present",
  email_domain_matches: "Email domain matches site",
  website_resolves: "Website resolves",
  dedicated_rights_path: "Dedicated rights path (not homepage)",
};

const METRIC_LABELS: Record<string, string> = {
  delete: "Delete",
  know_collected: "Know: collected",
  know_sold: "Know: sold / shared",
  optout: "Opt out of sale / sharing",
  limit: "Limit sensitive PI",
};

function fmtDate(value: string | null | undefined) {
  if (!value) return "—";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric" });
}

function pct(value: number | null | undefined) {
  if (value === null || value === undefined) return "—";
  return `${Math.round(value * 100)}%`;
}

export const dynamic = "force-dynamic";

export default async function BrokerDetailPage({ params }: { params: Promise<{ broker_id: string }> }) {
  const { broker_id } = await params;
  const apiUrl = process.env.API_URL ?? "http://127.0.0.1:8000";
  let broker: BrokerDetail | null = null;
  try {
    const res = await fetch(`${apiUrl}/api/registry/${encodeURIComponent(broker_id)}`, { cache: "no-store" });
    if (res.ok) broker = (await res.json()) as BrokerDetail;
  } catch {
    // handled below
  }

  if (!broker) {
    return (
      <div className="mx-auto w-full max-w-3xl px-4 py-16 sm:px-6 lg:px-8">
        <Card>
          <CardHeader>
            <CardTitle>Broker not available</CardTitle>
            <CardDescription>
              The registry API is unavailable or this broker could not be found. Start the FastAPI server on port 8000
              and try again.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button asChild>
              <Link href="/registry">
                <ArrowLeft className="h-4 w-4" /> Back to the index
              </Link>
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  const metrics = broker.metrics_json ?? {};
  const checks = broker.checks ?? [];

  return (
    <div className="mx-auto w-full max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      <Link href="/registry" className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-900">
        <ArrowLeft className="h-4 w-4" /> Back to the publishing index
      </Link>

      <div className="mt-4 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900 sm:text-3xl">{broker.name}</h1>
          {broker.website && (
            <a
              href={broker.website}
              target="_blank"
              rel="noreferrer"
              className="mt-1 inline-flex items-center gap-1 font-mono text-sm text-blue-700 hover:underline"
            >
              {broker.website_domain ?? broker.website} <ExternalLink className="h-3.5 w-3.5" />
            </a>
          )}
          <div className="mt-3 flex flex-wrap gap-1.5">
            <Badge variant="verified" className="gap-1">
              <ShieldCheck className="h-3 w-3" /> Registry listed · DROP covered
            </Badge>
            {broker.rights_is_homepage && <Badge variant="indicator">rights link is homepage</Badge>}
            {broker.email_domain_mismatch && <Badge variant="indicator">email domain mismatch</Badge>}
            {broker.rights_url_bare && <Badge variant="neutral">rights URL had no scheme</Badge>}
            {broker.categories.map((c) => (
              <Badge key={c} variant="outline">
                {c}
              </Badge>
            ))}
            {broker.sold_to.map((s) => (
              <Badge key={s} variant="default">
                sold to: {s}
              </Badge>
            ))}
          </div>
        </div>
        <Button variant="outline" size="sm" asChild>
          <Link href={`/lookup/${encodeURIComponent(broker.website_domain ?? "demo")}?requests=know,optout`}>
            Run lookup for this domain <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </Button>
      </div>

      <div className="mt-8 grid gap-4 lg:grid-cols-[1fr_0.9fr]">
        <div className="space-y-4">
          <Card>
            <CardHeader className="pb-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <CardTitle className="text-base">Publishing health</CardTitle>
                <HealthMeter score={broker.publishing_health?.total ?? null} />
              </div>
              <CardDescription>
                Factual link-health and completeness heuristic (0–100), not a legal compliance verdict.
              </CardDescription>
            </CardHeader>
            <CardContent>
              {broker.publishing_health ? (
                <ul className="space-y-2">
                  {Object.entries(broker.publishing_health.subscores).map(([key, value]) => (
                    <li key={key} className="flex items-center justify-between gap-3 text-sm">
                      <span className="text-slate-700">{SUBSCORE_LABELS[key] ?? key}</span>
                      <span className="font-mono text-slate-600">{value} pts</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-slate-500">
                  No live link check yet. Run the registry audit to compute a publishing-health score.
                </p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base">Self-reported request metrics</CardTitle>
              <CardDescription>
                From the broker&apos;s CPPA registry filing. Not independently verified.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-2 sm:grid-cols-4">
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                  <p className="text-[11px] font-medium uppercase tracking-wide text-slate-500">Fulfilled</p>
                  <p className="mt-1 text-lg font-semibold text-slate-900">{pct(broker.metrics.fulfillment_rate)}</p>
                </div>
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                  <p className="text-[11px] font-medium uppercase tracking-wide text-slate-500">Denied</p>
                  <p className="mt-1 text-lg font-semibold text-slate-900">{pct(broker.metrics.denial_rate)}</p>
                </div>
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                  <p className="text-[11px] font-medium uppercase tracking-wide text-slate-500">Median days</p>
                  <p className="mt-1 text-lg font-semibold text-slate-900">
                    {broker.metrics.delete_median_days === null ? "—" : `${broker.metrics.delete_median_days}d`}
                  </p>
                </div>
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                  <p className="text-[11px] font-medium uppercase tracking-wide text-slate-500">Delete requests</p>
                  <p className="mt-1 text-lg font-semibold text-slate-900">
                    {broker.metrics.delete_total === null ? "—" : broker.metrics.delete_total.toLocaleString()}
                  </p>
                </div>
              </div>

              {Object.keys(metrics).length > 0 && (
                <div className="overflow-x-auto">
                  <table className="w-full min-w-[520px] border-collapse text-left text-sm">
                    <thead>
                      <tr className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-500">
                        <th className="py-2 pr-4 font-medium">Request type</th>
                        <th className="py-2 pr-4 font-medium">Total</th>
                        <th className="py-2 pr-4 font-medium">Whole</th>
                        <th className="py-2 pr-4 font-medium">Part</th>
                        <th className="py-2 pr-4 font-medium">Denied</th>
                        <th className="py-2 font-medium">Median days</th>
                      </tr>
                    </thead>
                    <tbody>
                      {Object.entries(metrics)
                        .filter(([key, block]) => Boolean(block) && key !== "comments")
                        .map(([key, block]) => (
                          <tr key={key} className="border-b border-slate-100">
                            <td className="py-2 pr-4 font-medium text-slate-800">{METRIC_LABELS[key] ?? key}</td>
                            <td className="py-2 pr-4 text-slate-700">{block.total ?? "—"}</td>
                            <td className="py-2 pr-4 text-slate-700">{block.whole ?? "—"}</td>
                            <td className="py-2 pr-4 text-slate-700">{block.part ?? "—"}</td>
                            <td className="py-2 pr-4 text-slate-700">{block.denied ?? "—"}</td>
                            <td className="py-2 text-slate-700">{block.median_days ?? "—"}</td>
                          </tr>
                        ))}
                    </tbody>
                  </table>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        <div className="space-y-4">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base">Published contact and rights info</CardTitle>
              <CardDescription>From the broker&apos;s registry filing.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Rights URL</p>
                {broker.rights_url ? (
                  <a
                    href={broker.rights_url}
                    target="_blank"
                    rel="noreferrer"
                    className="break-all font-mono text-xs text-blue-700 hover:underline"
                  >
                    {broker.rights_url}
                  </a>
                ) : (
                  <p className="text-slate-500">Not provided</p>
                )}
              </div>
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Email</p>
                <p className="break-all font-mono text-xs text-slate-700">{broker.email ?? "—"}</p>
              </div>
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Phone</p>
                <p className="text-slate-700">{broker.phone ?? "—"}</p>
              </div>
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Address</p>
                <p className="text-slate-700">
                  {[broker.address, broker.city, broker.state, broker.zip_code, broker.country].filter(Boolean).join(", ") ||
                    "—"}
                </p>
              </div>
              {broker.regulated && broker.regulated.length > 0 && (
                <div>
                  <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Regulated by</p>
                  <div className="mt-1 flex flex-wrap gap-1.5">
                    {broker.regulated.map((r) => (
                      <Badge key={r} variant="neutral">
                        {r}
                      </Badge>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base">Live link checks</CardTitle>
              <CardDescription>Evidence captured by the registry auditor.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {checks.length === 0 ? (
                <p className="text-sm text-slate-500">No live link check yet. Run the registry audit to populate this.</p>
              ) : (
                checks.map((check) => (
                  <div key={`${check.kind}-${check.url}`} className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-medium uppercase tracking-wide text-slate-500">{check.kind}</span>
                      <Badge variant={check.http_status === 200 ? "verified" : "broken"}>
                        {check.error ? "error" : check.http_status ?? "—"}
                      </Badge>
                    </div>
                    <p className="mt-1 break-all font-mono text-slate-700">{check.final_url ?? check.url}</p>
                    <p className="mt-1 text-slate-500">
                      checked {fmtDate(check.checked_at)} · language found: {String(check.language_found)} · homepage:{" "}
                      {String(check.is_homepage)}
                    </p>
                    {check.snippet && <p className="mt-2 font-mono leading-5 text-slate-600">&ldquo;{check.snippet}&rdquo;</p>}
                    {check.error && <p className="mt-1 text-red-700">{check.error}</p>}
                  </div>
                ))
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base">DROP coverage</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm text-slate-600">
              <p>
                California&apos;s DROP system covers deletion requests to registered data brokers. Use it for deletion;
                this tool handles the gaps.
              </p>
              <p className="text-xs text-slate-500">
                DROP does not cover non-registered companies, breach follow-ups, missing contacts, deadline enforcement,
                or proof.
              </p>
              <Button variant="outline" size="sm" asChild>
                <a href="https://privacy.ca.gov/drop/" target="_blank" rel="noreferrer">
                  Open DROP <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>

      <p className="mt-8 text-xs leading-5 text-slate-500">
        Source: California Privacy Protection Agency Data Broker Registry ({broker.source_url ?? "registry.csv"}),
        retrieved {fmtDate(broker.retrieved_at)}. Publishing health and live checks are factual indicators, not legal
        advice.
      </p>
    </div>
  );
}
