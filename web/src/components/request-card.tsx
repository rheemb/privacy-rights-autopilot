import { CircleAlert, ExternalLink, FileText, ListChecks } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { CopyButton } from "@/components/copy-button";
import { MarkSentButton } from "@/components/mark-sent-button";
import type { RequestResult } from "@/lib/mock-data";

const ROUTE_LABEL: Record<RequestResult["routeType"], string> = {
  email: "Email",
  web_form: "Web form",
  toggle: "Toggle / link",
  registry: "Registry",
  none: "No route",
};

const STATUS_VARIANT = {
  verified: "verified",
  unverified: "indicator",
  conflict: "indicator",
  saved: "neutral",
} as const;

function EvidenceBlock({ request }: { request: RequestResult }) {
  if (request.evidence.length === 0) return null;
  return (
    <div>
      <p className="mb-1.5 text-xs font-medium uppercase tracking-wide text-slate-500">Evidence</p>
      <div className="space-y-2">
        {request.evidence.map((ev) => (
          <div key={`${ev.sourceUrl}-${ev.quote}`} className="rounded-lg border border-slate-200 bg-white p-3">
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
        ))}
      </div>
    </div>
  );
}

export function RequestCard({
  request,
  lookupId,
  company,
  jurisdiction,
}: {
  request: RequestResult;
  lookupId?: string;
  company?: string;
  jurisdiction?: string;
}) {
  const verified = request.status === "verified";
  const conflict = request.status === "conflict";

  return (
    <Card className="h-full">
      <CardHeader className="pb-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <CardTitle className="text-base">{request.label}</CardTitle>
          <div className="flex flex-wrap items-center gap-1.5">
            <Badge variant={STATUS_VARIANT[request.status]}>
              {verified
                ? request.saved
                  ? "Verified (saved)"
                  : "Verified"
                : conflict
                  ? "Sources disagree"
                  : request.status === "unverified"
                    ? "Could not verify"
                    : request.status}
            </Badge>
            {verified && <Badge variant="neutral">{ROUTE_LABEL[request.routeType]}</Badge>}
            {verified && <Badge variant="outline">{request.confidence} confidence</Badge>}
            {request.saved && request.savedCheckedAt && (
              <Badge variant="indicator">Last checked {request.savedCheckedAt}</Badge>
            )}
            {request.llmAssisted && <Badge variant="outline">LLM-assisted</Badge>}
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {conflict ? (
          <div className="space-y-3">
            <div className="flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">
              <CircleAlert className="mt-0.5 h-4 w-4 shrink-0" />
              <div>
                <p className="font-medium">Sources disagree for this request.</p>
                <p className="mt-1 text-amber-800">
                  {request.conflictNote ??
                    "The company and registry give conflicting information. No route or draft is shown."}
                </p>
              </div>
            </div>
            <EvidenceBlock request={request} />
            {request.officialPrivacyPage && (
              <Button variant="outline" size="sm" asChild>
                <a href={request.officialPrivacyPage} target="_blank" rel="noreferrer">
                  Open official privacy page <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </Button>
            )}
          </div>
        ) : verified ? (
          <>
            {request.saved && (
              <p className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-xs leading-5 text-amber-900">
                Live lookup could not verify this route. Showing the last checked result from{" "}
                {request.savedCheckedAt ?? "an earlier date"}.
              </p>
            )}
            <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="min-w-0">
                  {request.routeLabel && <p className="text-sm font-medium text-slate-900">{request.routeLabel}</p>}
                  <p className="break-all font-mono text-sm text-slate-700">{request.routeValue}</p>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  {request.routeValue && <CopyButton value={request.routeValue} />}
                  {request.routeValue && request.routeType !== "email" && (
                    <Button variant="outline" size="sm" asChild>
                      <a href={request.routeValue} target="_blank" rel="noreferrer">
                        Open <ExternalLink className="h-3.5 w-3.5" />
                      </a>
                    </Button>
                  )}
                </div>
              </div>
            </div>

            {request.steps && request.steps.length > 0 && (
              <div>
                <p className="mb-1.5 flex items-center gap-1.5 text-xs font-medium uppercase tracking-wide text-slate-500">
                  <ListChecks className="h-3.5 w-3.5" /> Steps
                </p>
                <ol className="list-decimal space-y-1 pl-5 text-sm text-slate-700">
                  {request.steps.map((step) => (
                    <li key={step}>{step}</li>
                  ))}
                </ol>
              </div>
            )}

            <EvidenceBlock request={request} />

            {request.letter && (
              <details className="group rounded-lg border border-slate-200 bg-white p-3">
                <summary className="flex cursor-pointer items-center gap-2 text-sm font-medium text-slate-800">
                  <FileText className="h-4 w-4 text-blue-700" /> Copy-ready request letter
                  <span className="ml-auto text-xs text-slate-400 group-open:hidden">Show</span>
                </summary>
                <pre className="mt-3 whitespace-pre-wrap rounded-md bg-slate-50 p-3 font-mono text-xs leading-5 text-slate-700">
                  {request.letter}
                </pre>
                <div className="mt-2">
                  <CopyButton value={request.letter} label="Copy letter" />
                </div>
              </details>
            )}

            {lookupId && company && jurisdiction && lookupId !== "demo" && (
              <div className="flex flex-wrap items-center gap-2 border-t border-slate-100 pt-3">
                <MarkSentButton
                  lookupId={lookupId}
                  company={company}
                  requestType={request.type}
                  jurisdiction={jurisdiction}
                />
                <span className="text-xs text-slate-500">
                  After you submit through the official channel, mark it sent to start the deadline clocks.
                </span>
              </div>
            )}
          </>
        ) : (
          <div className="space-y-3">
            <div className="flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">
              <CircleAlert className="mt-0.5 h-4 w-4 shrink-0" />
              <div>
                <p className="font-medium">No verified route for this request.</p>
                <p className="mt-1 text-amber-800">
                  We could not confirm a published channel that explicitly supports this request. No draft is shown.
                </p>
              </div>
            </div>
            {request.officialPrivacyPage && (
              <Button variant="outline" size="sm" asChild>
                <a href={request.officialPrivacyPage} target="_blank" rel="noreferrer">
                  Open official privacy page <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </Button>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
