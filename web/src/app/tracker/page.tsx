import { TrackerClient } from "@/components/tracker-client";
import { Badge } from "@/components/ui/badge";

export const metadata = {
  title: "Tracker | Privacy Rights Autopilot",
};

export default function TrackerPage() {
  return (
    <div className="mx-auto w-full max-w-4xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="max-w-2xl">
        <Badge variant="default">Deadline tracker</Badge>
        <h1 className="mt-4 text-3xl font-semibold tracking-tight text-slate-900">My requests</h1>
        <p className="mt-3 leading-7 text-slate-600">
          Mark a request as sent, watch the legal clock, log reply notes, and generate an escalation draft if a
          deadline passes. No auto-filing, no sensitive identifiers.
        </p>
      </div>
      <div className="mt-8">
        <TrackerClient />
      </div>
    </div>
  );
}
