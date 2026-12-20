"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AlertTriangle, Clock, FileText, RefreshCw, Save } from "lucide-react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { CopyButton } from "@/components/copy-button";
import { getSessionId } from "@/lib/session";

interface ClockInfo {
  key: string;
  label: string;
  due_at: string;
  days_remaining: number;
  overdue: boolean;
  text: string;
}

interface TrackedRequest {
  id: number;
  lookup_id: string | null;
  company: string;
  request_type: string;
  request_label: string;
  jurisdiction: string;
  sent_at: string;
  ack_due_at: string | null;
  response_due_at: string | null;
  optout_due_at: string | null;
  extension_due_at: string | null;
  status: string;
  notes: string;
  clocks: ClockInfo[];
  overdue: boolean;
  overdue_clocks: string[];
  escalation_available: boolean;
}

function fmtDate(value: string | null | undefined) {
  if (!value) return "—";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric", timeZone: "UTC" });
}

export function TrackerClient() {
  const [items, setItems] = useState<TrackedRequest[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [drafts, setDrafts] = useState<Record<number, string>>({});
  const [escalations, setEscalations] = useState<Record<number, string>>({});
  const [openEscalation, setOpenEscalation] = useState<number | null>(null);
  const [busyId, setBusyId] = useState<number | null>(null);

  async function fetchRequests(showLoading: boolean) {
    if (showLoading) {
      setLoading(true);
      setError(null);
    }
    try {
      const res = await fetch("/api/requests", {
        cache: "no-store",
        headers: { "X-Session-Id": getSessionId() },
      });
      if (!res.ok) throw new Error("request failed");
      const data = await res.json();
      setItems(Array.isArray(data.items) ? data.items : []);
      setError(null);
    } catch {
      setError("Could not load tracked requests. Make sure the API is running on port 8000.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let cancelled = false;
    async function loadInitial() {
      try {
        const res = await fetch("/api/requests", {
          cache: "no-store",
          headers: { "X-Session-Id": getSessionId() },
        });
        if (!res.ok) throw new Error("request failed");
        const data = await res.json();
        if (!cancelled) {
          setItems(Array.isArray(data.items) ? data.items : []);
          setError(null);
        }
      } catch {
        if (!cancelled) {
          setError("Could not load tracked requests. Make sure the API is running on port 8000.");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    void loadInitial();
    return () => {
      cancelled = true;
    };
  }, []);

  function replaceItem(updated: TrackedRequest) {
    setItems((prev) => prev.map((item) => (item.id === updated.id ? updated : item)));
  }

  async function saveNotes(item: TrackedRequest) {
    setBusyId(item.id);
    try {
      const notes = drafts[item.id] ?? item.notes;
      const res = await fetch(`/api/requests/${item.id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json", "X-Session-Id": getSessionId() },
        body: JSON.stringify({ notes }),
      });
      if (!res.ok) throw new Error("request failed");
      const updated = (await res.json()) as TrackedRequest;
      replaceItem(updated);
      setDrafts((prev) => {
        const next = { ...prev };
        delete next[item.id];
        return next;
      });
      toast.success("Notes saved");
    } catch {
      toast.error("Could not save notes");
    } finally {
      setBusyId(null);
    }
  }

  async function markReplied(item: TrackedRequest) {
    setBusyId(item.id);
    try {
      const res = await fetch(`/api/requests/${item.id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json", "X-Session-Id": getSessionId() },
        body: JSON.stringify({ status: "replied" }),
      });
      if (!res.ok) throw new Error("request failed");
      const updated = (await res.json()) as TrackedRequest;
      replaceItem(updated);
      toast.success("Marked as replied — clocks stopped");
    } catch {
      toast.error("Could not update request");
    } finally {
      setBusyId(null);
    }
  }

  async function toggleEscalation(item: TrackedRequest) {
    if (openEscalation === item.id) {
      setOpenEscalation(null);
      return;
    }
    setOpenEscalation(item.id);
    if (escalations[item.id]) return;
    try {
      const res = await fetch(`/api/requests/${item.id}/escalation`, {
        cache: "no-store",
        headers: { "X-Session-Id": getSessionId() },
      });
      if (!res.ok) throw new Error("request failed");
      const data = await res.json();
      setEscalations((prev) => ({ ...prev, [item.id]: data.body }));
    } catch {
      toast.error("Could not generate escalation draft");
      setOpenEscalation(null);
    }
  }

  if (loading) {
    return (
      <div className="space-y-4">
        {[1, 2].map((item) => (
          <div key={item} className="h-44 animate-pulse rounded-xl border border-slate-200 bg-white" />
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <Card>
        <CardContent className="space-y-3 p-6">
          <p className="text-sm text-slate-700">{error}</p>
          <Button variant="outline" size="sm" onClick={() => void fetchRequests(true)}>
            <RefreshCw className="h-3.5 w-3.5" /> Retry
          </Button>
        </CardContent>
      </Card>
    );
  }

  if (items.length === 0) {
    return (
      <Card>
        <CardContent className="space-y-3 p-8 text-center">
          <p className="font-medium text-slate-900">No tracked requests yet</p>
          <p className="text-sm text-slate-600">
            Run a lookup, then choose “Mark as sent” on a verified route after you submit it through the official
            channel.
          </p>
          <Button asChild>
            <Link href="/">Run a lookup</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      {items.map((item) => {
        const isOverdue = item.overdue;
        const isReplied = item.status === "replied";
        const isClosed = item.status === "closed";
        const statusVariant = isOverdue ? "broken" : isReplied || isClosed ? "verified" : "neutral";
        const statusText = isOverdue ? "Overdue" : isReplied ? "Replied" : isClosed ? "Closed" : "On track";
        return (
          <Card key={item.id}>
            <CardHeader className="pb-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <CardTitle className="text-base">
                    {item.company} · {item.request_label}
                  </CardTitle>
                  <p className="mt-1 text-xs text-slate-500">
                    Sent {fmtDate(item.sent_at)} · {item.jurisdiction === "EU" ? "EU (GDPR)" : "California (CCPA/CPRA)"}
                  </p>
                </div>
                <Badge variant={statusVariant}>{statusText}</Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex flex-wrap gap-2">
                {item.clocks.map((clock) => (
                  <Badge
                    key={clock.key}
                    variant={clock.overdue ? "broken" : clock.key === "extension" ? "outline" : "neutral"}
                    className="gap-1"
                  >
                    {clock.key !== "extension" && <Clock className="h-3 w-3" />} {clock.text}
                  </Badge>
                ))}
              </div>

              <div>
                <label htmlFor={`notes-${item.id}`} className="mb-1.5 block text-xs font-medium uppercase tracking-wide text-slate-500">
                  Reply notes
                </label>
                <textarea
                  id={`notes-${item.id}`}
                  value={drafts[item.id] ?? item.notes}
                  onChange={(e) => setDrafts((prev) => ({ ...prev, [item.id]: e.target.value }))}
                  rows={2}
                  placeholder="Record response dates, outcome, or reference numbers (no sensitive identifiers)…"
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-1"
                />
                <div className="mt-2 flex flex-wrap items-center gap-2">
                  <Button variant="outline" size="sm" onClick={() => void saveNotes(item)} disabled={busyId === item.id}>
                    <Save className="h-3.5 w-3.5" /> Save notes
                  </Button>
                  {item.status === "sent" && (
                    <Button variant="outline" size="sm" onClick={() => void markReplied(item)} disabled={busyId === item.id}>
                      Mark replied
                    </Button>
                  )}
                </div>
              </div>

              {item.escalation_available && (
                <div className="rounded-lg border border-amber-200 bg-amber-50 p-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="flex items-center gap-1.5 text-sm font-medium text-amber-900">
                      <AlertTriangle className="h-4 w-4" /> Deadline passed — generate an escalation draft
                    </p>
                    <Button variant="outline" size="sm" onClick={() => void toggleEscalation(item)}>
                      <FileText className="h-3.5 w-3.5" />
                      {openEscalation === item.id ? "Hide draft" : "Escalate"}
                    </Button>
                  </div>
                  {openEscalation === item.id && escalations[item.id] && (
                    <div className="mt-3 space-y-2">
                      <pre className="whitespace-pre-wrap rounded-md border border-amber-200 bg-white p-3 font-mono text-xs leading-5 text-slate-700">
                        {escalations[item.id]}
                      </pre>
                      <CopyButton value={escalations[item.id]} label="Copy escalation draft" />
                    </div>
                  )}
                </div>
              )}
            </CardContent>
          </Card>
        );
      })}
      <p className="text-xs leading-5 text-slate-500">
        Deadlines are general information, not legal advice. Business days are counted Monday–Friday and exclude US
        federal holidays. The app does not file complaints for you. Notes are stored without sensitive identifiers.
      </p>
    </div>
  );
}
