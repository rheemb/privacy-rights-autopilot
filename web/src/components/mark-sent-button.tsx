"use client";

import { useState } from "react";
import Link from "next/link";
import { Check, Clock } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { getSessionId } from "@/lib/session";

export function MarkSentButton({
  lookupId,
  company,
  requestType,
  jurisdiction,
}: {
  lookupId: string;
  company: string;
  requestType: string;
  jurisdiction: string;
}) {
  const [state, setState] = useState<"idle" | "saving" | "done">("idle");

  async function markSent() {
    setState("saving");
    try {
      const res = await fetch("/api/requests", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Session-Id": getSessionId() },
        body: JSON.stringify({
          lookup_id: lookupId,
          company,
          request_type: requestType,
          jurisdiction,
        }),
      });
      if (!res.ok) throw new Error("request failed");
      setState("done");
      toast.success("Added to tracker — deadline clocks started");
    } catch {
      setState("idle");
      toast.error("Could not add to tracker. Is the API running?");
    }
  }

  if (state === "done") {
    return (
      <div className="flex flex-wrap items-center gap-2">
        <Button variant="secondary" size="sm" disabled>
          <Check className="h-3.5 w-3.5" /> Tracked
        </Button>
        <Link href="/tracker" className="text-xs font-medium text-blue-700 hover:underline">
          View tracker →
        </Link>
      </div>
    );
  }

  return (
    <Button variant="outline" size="sm" onClick={markSent} disabled={state === "saving"}>
      <Clock className="h-3.5 w-3.5" />
      {state === "saving" ? "Adding…" : "Mark as sent"}
    </Button>
  );
}
