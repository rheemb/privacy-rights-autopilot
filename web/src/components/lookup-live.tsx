"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  CircleAlert,
  Download,
  ExternalLink,
  Globe2,
  Loader2,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { DropHandoff } from "@/components/drop-handoff";
import { HealthMeter } from "@/components/health-meter";
import { PrintButton } from "@/components/print-button";
import { RequestCard } from "@/components/request-card";
import {
  mockAgents,
  mockLookup,
  mockRequests,
  type AgentStep,
  type RegistryMock,
  type RequestResult,
} from "@/lib/mock-data";

interface LookupData {
  id: string;
  domain: string;
  jurisdiction: string;
  checkedAt: string;
  agents: AgentStep[];
  requests: RequestResult[];
  registry: RegistryMock;
  savedFallback?: boolean;
  saved?: boolean;
}

interface LookupLiveProps {
  domain: string;
  requests: string[];
  jurisdiction: string;
}

function AgentCard({ agent }: { agent: AgentStep }) {
  return (
    <div className="flex items-center justify-between gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2">
      <div className="min-w-0">
        <p className="truncate text-xs font-medium text-slate-800">{agent.name}</p>
        <p className="truncate text-[11px] text-slate-500">{agent.detail}</p>
      </div>
      <div className="flex shrink-0 items-center gap-1.5">
        {agent.ms !== undefined && <span className="font-mono text-[11px] text-slate-500">{agent.ms}ms</span>}
        {agent.status === "failed" ? (
          <CircleAlert className="h-4 w-4 text-amber-600" />
        ) : agent.status === "running" ? (
          <Loader2 className="h-4 w-4 animate-spin text-blue-700" />
        ) : (
          <CheckCircle2 className="h-4 w-4 text-emerald-600" />
        )}
      </div>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
      <p className="text-[11px] font-medium uppercase tracking-wide text-slate-500">{label}</p>
      <p className="mt-1 text-lg font-semibold text-slate-900">{value}</p>
    </div>
  );
}

function pct(value: number | null) {
  return value === null ? "—" : `${Math.round(value * 100)}%`;
}

function sampleData(domain: string, jurisdiction: string, requests: string[]): LookupData {
  const selected = requests.length ? requests : ["know", "optout"];
  return {
    id: "demo",
    domain,
    jurisdiction,
    checkedAt: mockLookup.checkedAt,
    agents: mockAgents,
    requests: mockRequests.filter((request) => selected.includes(request.type)),
    registry: mockLookup.registry,
    savedFallback: false,
  };
}

export function LookupLive({ domain, requests, jurisdiction }: LookupLiveProps) {
  const requestsKey = requests.join(",");
  const [agents, setAgents] = useState<AgentStep[]>([]);
  const [data, setData] = useState<LookupData | null>(null);
  const [phase, setPhase] = useState<"streaming" | "done" | "sample">("streaming");
  const [usingSaved, setUsingSaved] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    let es: EventSource | null = null;

    const fallback = async () => {
      // 1) Non-streaming live lookup
      try {
        const res = await fetch("/api/lookup", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ domain, requests: requestsKey.split(","), jurisdiction }),
        });
        if (res.ok) {
          const result = (await res.json()) as LookupData;
          if (!cancelled) {
            setData(result);
            setPhase("done");
          }
          return;
        }
      } catch {
        // continue to saved lookup
      }
      // 2) Saved dated result for this domain
      try {
        const res = await fetch(`/api/lookup/saved?domain=${encodeURIComponent(domain)}`);
        if (res.ok) {
          const result = (await res.json()) as LookupData;
          if (!cancelled) {
            setData(result);
            setUsingSaved(true);
            setPhase("done");
          }
          return;
        }
      } catch {
        // continue to sample
      }
      // 3) Sample preview only when the API is unreachable
      if (!cancelled) {
        setData(sampleData(domain, jurisdiction, requestsKey.split(",")));
        setPhase("sample");
      }
    };

    const params = new URLSearchParams({ domain, requests: requestsKey, jurisdiction });
    es = new EventSource(`/api/lookup/stream?${params.toString()}`);

    es.addEventListener("agent", (event) => {
      if (cancelled) return;
      try {
        const payload = JSON.parse((event as MessageEvent).data) as AgentStep;
        setAgents((prev) => {
          const index = prev.findIndex((item) => item.name === payload.name);
          if (index === -1) return [...prev, payload];
          const next = [...prev];
          next[index] = payload;
          return next;
        });
      } catch {
        // ignore malformed event
      }
    });

    es.addEventListener("result", (event) => {
      if (cancelled) return;
      try {
        const result = JSON.parse((event as MessageEvent).data) as LookupData;
        setData(result);
        setPhase("done");
      } catch {
        setErrorMessage("Could not parse the lookup result.");
      } finally {
        es?.close();
      }
    });

    es.addEventListener("error", () => {
      if (cancelled) return;
      es?.close();
      void fallback();
    });

    return () => {
      cancelled = true;
      es?.close();
    };
  }, [domain, requestsKey, jurisdiction]);

  const loading = phase === "streaming" && data === null;
  const isSample = phase === "sample";
  const displayData = data ?? sampleData(domain, jurisdiction, requestsKey.split(","));
  const displayAgents = data?.agents ?? agents;
  const jurisdictionLabel = displayData.jurisdiction === "EU" ? "European Union (GDPR)" : "California (CCPA/CPRA)";
  const evidence = displayData.requests.flatMap((request) => request.evidence);
  const registry = displayData.registry;
  const anySaved =
    usingSaved ||
    Boolean(displayData.saved) ||
    Boolean(displayData.savedFallback) ||
    displayData.requests.some((request) => request.saved);

  return (
    <div className="mx-auto w-full max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="no-print flex flex-wrap items-start justify-between gap-4">
        <div>
          <Link href="/" className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-900">
            <ArrowLeft className="h-4 w-4" /> New lookup
          </Link>
          <h1 className="mt-2 text-2xl font-semibold tracking-tight text-slate-900 sm:text-3xl">{domain}</h1>
          <div className="mt-2 flex flex-wrap items-center gap-2">
            <Badge variant="outline" className="gap-1">
              <Globe2 className="h-3 w-3" /> {jurisdictionLabel}
            </Badge>
            {!loading && <Badge variant="neutral">Checked {displayData.checkedAt}</Badge>}
            {isSample ? (
              <Badge variant="indicator">Sample preview</Badge>
            ) : loading ? (
              <Badge variant="default" className="gap-1">
                <Loader2 className="h-3 w-3 animate-spin" /> Streaming live
              </Badge>
            ) : anySaved ? (
              <Badge variant="indicator">Saved fallback</Badge>
            ) : (
              <Badge variant="verified">Live lookup</Badge>
            )}
          </div>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" asChild>
            <Link href="/">Re-run</Link>
          </Button>
          {data && displayData.id !== "demo" ? (
            <Button variant="outline" size="sm" asChild>
              <a
                href={`/api/lookup/${encodeURIComponent(displayData.id)}/export.pdf`}
                target="_blank"
                rel="noreferrer"
              >
                <Download className="h-4 w-4" /> Export PDF
              </a>
            </Button>
          ) : (
            <PrintButton />
          )}
        </div>
      </div>

      {isSample && (
        <div className="mt-4 flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">
          <Sparkles className="mt-0.5 h-4 w-4 shrink-0" />
          <p>
            <span className="font-medium">Sample data preview.</span> The live lookup API was not reachable, so this
            page is showing illustrative data.
          </p>
        </div>
      )}

      {anySaved && !isSample && (
        <div className="mt-4 flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">
          <Sparkles className="mt-0.5 h-4 w-4 shrink-0" />
          <p>
            {usingSaved
              ? `Live lookup is unavailable — showing the last checked result from ${displayData.checkedAt}.`
              : "Live lookup could not verify some routes; showing last checked saved results where available."}
          </p>
        </div>
      )}

      {errorMessage && (
        <div className="mt-4 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-800">{errorMessage}</div>
      )}

      <Card className="mt-6">
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Agents</CardTitle>
          <CardDescription>
            {loading ? "Streaming live evidence pipeline" : "Evidence pipeline for this lookup"}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {displayAgents.length === 0 ? (
            <div className="flex items-center gap-2 text-sm text-slate-500">
              <Loader2 className="h-4 w-4 animate-spin" /> Connecting to the lookup pipeline…
            </div>
          ) : (
            <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
              {displayAgents.map((agent) => (
                <AgentCard key={agent.name} agent={agent} />
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {loading ? (
        <section className="mt-8">
          <h2 className="text-lg font-semibold tracking-tight text-slate-900">Request routes</h2>
          <div className="mt-3 rounded-lg border border-blue-200 bg-blue-50 px-4 py-3 text-sm leading-6 text-blue-900">
            Checking published privacy pages for a request channel. If we can verify one, you&apos;ll see the source and
            the exact wording.
          </div>
          <div className="mt-4 grid gap-4 lg:grid-cols-2">
            {[1, 2].map((item) => (
              <div key={item} className="h-56 animate-pulse rounded-xl border border-slate-200 bg-white" />
            ))}
          </div>
        </section>
      ) : (
        <>
          <section className="mt-8">
            <h2 className="text-lg font-semibold tracking-tight text-slate-900">Request routes</h2>
            <p className="mt-1 text-sm text-slate-600">
              Each request gets its own evidence-backed result. A route for one request does not verify another.
            </p>
            {displayData.requests.length === 0 ? (
              <div className="mt-4 rounded-lg border border-dashed border-slate-300 p-6 text-sm text-slate-500">
                No request types were selected. Go back and choose at least one.
              </div>
            ) : (
              <div className="mt-4 grid gap-4 lg:grid-cols-2">
                {displayData.requests.map((request) => (
                  <RequestCard
                    key={request.type}
                    request={request}
                    lookupId={displayData.id === "demo" ? undefined : displayData.id}
                    company={displayData.domain}
                    jurisdiction={displayData.jurisdiction}
                  />
                ))}
              </div>
            )}
          </section>

          <section className="mt-8 grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
            <Card>
              <CardHeader className="pb-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <CardTitle className="text-base">Registry check</CardTitle>
                  {registry.registered ? (
                    <Badge variant="verified" className="gap-1">
                      <ShieldCheck className="h-3 w-3" /> Registered California data broker
                    </Badge>
                  ) : (
                    <Badge variant="neutral">Not found in the 2026 CPPA registry</Badge>
                  )}
                </div>
                <CardDescription>
                  Registry-reported data is labeled separately from company-published evidence.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {registry.registered ? (
                  <>
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <div>
                        <p className="font-medium text-slate-900">{registry.name}</p>
                        <p className="text-xs text-slate-500">Matched by domain · DROP covered</p>
                      </div>
                      <HealthMeter score={registry.health} />
                    </div>
                    <div className="grid gap-2 sm:grid-cols-4">
                      <Metric label="Fulfilled" value={pct(registry.metrics.fulfillmentRate ?? null)} />
                      <Metric label="Denied" value={pct(registry.metrics.denialRate)} />
                      <Metric
                        label="Median days"
                        value={registry.metrics.medianDays === null ? "—" : `${registry.metrics.medianDays}d`}
                      />
                      <Metric
                        label="Delete requests"
                        value={
                          registry.metrics.deleteTotal === null ? "—" : registry.metrics.deleteTotal.toLocaleString()
                        }
                      />
                    </div>
                    <p className="text-xs text-slate-500">
                      Fulfillment, denial, and response-day figures are self-reported in the CPPA registry and are not
                      independently verified.
                    </p>
                    <div className="flex flex-wrap gap-2">
                      <Button variant="outline" size="sm" asChild>
                        <Link href="/registry">
                          Open publishing index <ArrowRight className="h-3.5 w-3.5" />
                        </Link>
                      </Button>
                      <Button variant="outline" size="sm" asChild>
                        <a href="https://privacy.ca.gov/drop/" target="_blank" rel="noreferrer">
                          DROP: delete from registered brokers <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      </Button>
                    </div>
                  </>
                ) : (
                  <>
                    <p className="text-sm leading-6 text-slate-600">
                      This domain was not matched to a listed broker in the 2026 California Data Broker Registry.
                      Absence from the registry does not by itself mean non-compliance — only businesses meeting the
                      statutory data-broker definition must register.
                    </p>
                    <div className="flex flex-wrap gap-2">
                      <Button variant="outline" size="sm" asChild>
                        <Link href="/registry">
                          Explore the publishing index <ArrowRight className="h-3.5 w-3.5" />
                        </Link>
                      </Button>
                      <Button variant="outline" size="sm" asChild>
                        <a href="https://privacy.ca.gov/drop/" target="_blank" rel="noreferrer">
                          About DROP <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      </Button>
                    </div>
                  </>
                )}
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-base">Evidence trail</CardTitle>
                <CardDescription>Every claim links to its source, quote, and date checked.</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2">
                {evidence.length === 0 ? (
                  <p className="text-sm text-slate-500">No evidence items for the selected requests.</p>
                ) : (
                  evidence.map((ev) => (
                    <div key={`${ev.sourceUrl}-${ev.quote}`} className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                      <p className="font-mono text-xs leading-5 text-slate-700">&ldquo;{ev.quote}&rdquo;</p>
                      <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
                        <a
                          href={ev.sourceUrl}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 hover:text-blue-700 hover:underline"
                        >
                          {ev.sourceType} · {ev.sourceUrl} <ExternalLink className="h-3 w-3" />
                        </a>
                        <span>checked {ev.checkedAt}</span>
                      </div>
                    </div>
                  ))
                )}
                <p className="pt-1 text-xs text-slate-500">
                  Screenshot and HAR-lite capture are optional modules and are added only if the schedule allows.
                </p>
              </CardContent>
            </Card>
          </section>

          <div className="mt-4">
            <DropHandoff registered={registry.registered} brokerName={registry.name} />
          </div>
        </>
      )}

      <p className="mt-8 text-xs leading-5 text-slate-500">
        General information, not legal advice. The app never submits requests for you. You fill in identifying details
        locally and submit through the official channel.
      </p>
    </div>
  );
}
