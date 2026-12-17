import Link from "next/link";
import { ExternalLink, ShieldCheck } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export function DropHandoff({ registered, brokerName }: { registered: boolean; brokerName?: string }) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <CardTitle className="text-base">DROP handoff</CardTitle>
          {registered ? (
            <Badge variant="verified" className="gap-1">
              <ShieldCheck className="h-3 w-3" /> DROP covers deletion for this broker
            </Badge>
          ) : (
            <Badge variant="neutral">Not in the 2026 registry</Badge>
          )}
        </div>
        <CardDescription>
          California&apos;s Delete Request and Opt-out Platform is the state route for registered data brokers.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-3 text-sm leading-6 text-slate-600">
        <p>
          {registered
            ? `${brokerName ?? "This broker"} is a registered California data broker. Use DROP for deletion requests to registered brokers; this tool covers the gaps DROP does not.`
            : "DROP covers registered data brokers for deletion. If this company is not listed, DROP may not reach it — use the route above or the official privacy page."}
        </p>
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">What DROP does not cover</p>
          <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-slate-600">
            <li>Non-registered companies</li>
            <li>Breach follow-ups</li>
            <li>Missing contacts</li>
            <li>Deadline enforcement</li>
            <li>Proof and escalation</li>
          </ul>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="outline" size="sm" asChild>
            <a href="https://privacy.ca.gov/drop/" target="_blank" rel="noreferrer">
              Open DROP <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </Button>
          <Button variant="ghost" size="sm" asChild>
            <Link href="/methodology">Methodology</Link>
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
