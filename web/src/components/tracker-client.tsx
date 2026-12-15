"use client";

import { useState } from "react";
import { AlertTriangle, Clock, FileText } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { CopyButton } from "@/components/copy-button";

interface TrackedRequest {
  id: string;
  company: string;
  requestType: string;
  sentAt: string;
  ackDue: string;
  responseDue: string;
  status: "on_track" | "overdue";
  notes: string;
}

const initialRequests: TrackedRequest[] = [
  {
    id: "req-1",
    company: "acme.com",
    requestType: "Right to know",
    sentAt: "Dec 15, 2026",
    ackDue: "Ack due in 8 business days",
    responseDue: "Response due in 44 days",
    status: "on_track",
    notes: "Waiting for response…",
  },
  {
    id: "req-2",
    company: "beta-metrics.example",
    requestType: "Opt out of sale/share",
    sentAt: "Dec 1, 2026",
    ackDue: "OVERDUE by 3 business days",
    responseDue: "Response due in 29 days",
    status: "overdue",
    notes: "",
  },
];

function escalationText(request: TrackedRequest) {
  return `To: privacy@${request.company}\nSubject: Follow-up on ${request.requestType} request — overdue response\n\nI submitted a ${request.requestType.toLowerCase()} request on ${request.sentAt}. The response deadline has passed and I have not received a substantive response.\n\nPlease confirm the status of my request and provide the requested information without further delay.\n\nIf I do not receive a response, I intend to file a complaint with the California Privacy Protection Agency and the California Attorney General.\n\nSincerely,\n[Full name]\n[Email address]\n\n---\nComplaint draft (CPPA / California Attorney General)\n\nI am a California resident. I submitted a ${request.requestType.toLowerCase()} request to ${request.company} on ${request.sentAt}. The company has not responded within the deadline required by the CCPA/CPRA. I am requesting that the agency review this failure to respond.\n\n[Add your contact details and any supporting dates or confirmation numbers.]`;
}

export function TrackerClient() {
  const [requests, setRequests] = useState<TrackedRequest[]>(initialRequests);
  const [openEscalation, setOpenEscalation] = useState<string | null>(null);

  function updateNotes(id: string, notes: string) {
    setRequests((prev) => prev.map((r) => (r.id === id ? { ...r, notes } : r)));
  }

  return (
    <div className="space-y-4">
      {requests.map((request) => (
        <Card key={request.id}>
          <CardHeader className="pb-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <CardTitle className="text-base">
                  {request.company} · {request.requestType}
                </CardTitle>
                <p className="mt-1 text-xs text-slate-500">Sent {request.sentAt}</p>
              </div>
              <Badge variant={request.status === "overdue" ? "broken" : "verified"}>
                {request.status === "overdue" ? "Overdue" : "On track"}
              </Badge>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex flex-wrap gap-2">
              <Badge variant={request.status === "overdue" ? "broken" : "neutral"} className="gap-1">
                <Clock className="h-3 w-3" /> {request.ackDue}
              </Badge>
              <Badge variant="neutral" className="gap-1">
                <Clock className="h-3 w-3" /> {request.responseDue}
              </Badge>
            </div>

            <div>
              <label htmlFor={`notes-${request.id}`} className="mb-1.5 block text-xs font-medium uppercase tracking-wide text-slate-500">
                Reply notes
              </label>
              <textarea
                id={`notes-${request.id}`}
                value={request.notes}
                onChange={(e) => updateNotes(request.id, e.target.value)}
                rows={2}
                placeholder="Record response dates, outcome, or reference numbers (no sensitive identifiers)…"
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-1"
              />
            </div>

            {request.status === "overdue" && (
              <div className="rounded-lg border border-amber-200 bg-amber-50 p-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="flex items-center gap-1.5 text-sm font-medium text-amber-900">
                    <AlertTriangle className="h-4 w-4" /> Deadline passed — generate an escalation draft
                  </p>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setOpenEscalation(openEscalation === request.id ? null : request.id)}
                  >
                    <FileText className="h-3.5 w-3.5" />
                    {openEscalation === request.id ? "Hide draft" : "Escalate"}
                  </Button>
                </div>
                {openEscalation === request.id && (
                  <div className="mt-3 space-y-2">
                    <pre className="whitespace-pre-wrap rounded-md border border-amber-200 bg-white p-3 font-mono text-xs leading-5 text-slate-700">
                      {escalationText(request)}
                    </pre>
                    <CopyButton value={escalationText(request)} label="Copy escalation draft" />
                  </div>
                )}
              </div>
            )}
          </CardContent>
        </Card>
      ))}
      <p className="text-xs leading-5 text-slate-500">
        Countdowns are shown for illustration until the tracker is wired to the deadline calculator. Deadlines are
        general information, not legal advice. The app does not file complaints for you.
      </p>
    </div>
  );
}
