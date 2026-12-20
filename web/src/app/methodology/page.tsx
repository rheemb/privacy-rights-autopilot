import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export const metadata = {
  title: "Methodology | Privacy Rights Autopilot",
};

const clocks = [
  ["CCPA/CPRA — confirm receipt (know / delete / correct)", "10 business days"],
  ["CCPA/CPRA — respond to know / delete / correct", "45 calendar days; max 90 with extension notice"],
  ["CCPA/CPRA — honor opt-out of sale/share", "15 business days"],
  ["GDPR — respond to a data subject request", "1 month; max 3 months with extension notice"],
  ["GDPR — breach notification to regulator", "72 hours after becoming aware"],
  ["GDPR — notify affected individuals", "Without undue delay when risk is high"],
];

const healthFactors = [
  ["Rights URL resolves (200)", "30"],
  ["Rights page has opt-out / consumer-rights language", "25"],
  ["Email present", "15"],
  ["Email domain matches site", "10"],
  ["Website resolves", "10"],
  ["Dedicated rights path (not homepage)", "10"],
];

export default function MethodologyPage() {
  return (
    <div className="mx-auto w-full max-w-4xl px-4 py-10 sm:px-6 lg:px-8">
      <Badge variant="default">Methodology & limitations</Badge>
      <h1 className="mt-4 text-3xl font-semibold tracking-tight text-slate-900">How this works</h1>
      <p className="mt-3 leading-7 text-slate-600">
        Privacy Rights Autopilot is an evidence-first consumer tool. It finds published privacy request routes, drafts
        requests you submit yourself, and tracks deadlines. It is general information, not legal advice.
      </p>

      <div className="mt-8 space-y-4">
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">Data sources</CardTitle>
            <CardDescription>Official public sources plus live checks of public company pages.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-sm leading-6 text-slate-600">
            <p>
              <strong className="text-slate-800">California Data Broker Registry:</strong>{" "}
              <a
                className="text-blue-700 hover:underline"
                href="https://cppa.ca.gov/data_broker_registry/"
                target="_blank"
                rel="noreferrer"
              >
                cppa.ca.gov/data_broker_registry
              </a>{" "}
              (current CSV and prior-year files). The 2026 CSV has 625 brokers and 78 columns.
            </p>
            <p>
              <strong className="text-slate-800">DROP:</strong>{" "}
              <a className="text-blue-700 hover:underline" href="https://privacy.ca.gov/drop/" target="_blank" rel="noreferrer">
                privacy.ca.gov/drop
              </a>{" "}
              — California&apos;s Delete Request and Opt-out Platform for registered data brokers.
            </p>
            <p>
              <strong className="text-slate-800">Obligations & FAQ:</strong>{" "}
              <a className="text-blue-700 hover:underline" href="https://privacy.ca.gov/data-brokers/" target="_blank" rel="noreferrer">
                privacy.ca.gov/data-brokers
              </a>{" "}
              and{" "}
              <a className="text-blue-700 hover:underline" href="https://cppa.ca.gov/faq.html" target="_blank" rel="noreferrer">
                cppa.ca.gov/faq
              </a>
              .
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">Publishing-health score</CardTitle>
            <CardDescription>
              A factual link-health and completeness heuristic from 0 to 100. It is not a legal compliance verdict.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2 text-sm">
              {healthFactors.map(([label, points]) => (
                <li key={label} className="flex items-center justify-between gap-3">
                  <span className="text-slate-700">{label}</span>
                  <span className="font-mono text-slate-600">{points} pts</span>
                </li>
              ))}
            </ul>
            <p className="mt-4 text-xs leading-5 text-slate-500">
              Fulfillment rate, denial rate, response days, and volume are self-reported by brokers in the CPPA
              registry and are shown separately. They are not independently verified. A high denial rate may be
              legitimate (for example, the broker may hold no data about a requester). Absence from the registry does
              not by itself mean non-compliance.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">Deadline clocks</CardTitle>
            <CardDescription>General information, not legal advice. Deadlines can have exceptions and extensions.</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[520px] border-collapse text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-500">
                    <th className="py-2 pr-4 font-medium">Clock</th>
                    <th className="py-2 font-medium">Deadline</th>
                  </tr>
                </thead>
                <tbody>
                  {clocks.map(([label, value]) => (
                    <tr key={label} className="border-b border-slate-100">
                      <td className="py-2 pr-4 text-slate-700">{label}</td>
                      <td className="py-2 text-slate-700">{value}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="mt-4 text-xs leading-5 text-slate-500">
              Business days are counted Monday–Friday and exclude US federal holidays (observed dates). The tracker
              starts clocks when you mark a request as sent. For California opt-out requests it shows the
              15-business-day opt-out clock; for know/delete/correct it shows the acknowledgment and response clocks.
              These are general information, not legal advice.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">What this tool does not do</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm leading-6 text-slate-600">
            <p>
              It does not submit requests for you, store request-draft identifying details on the server, or bulk-delete
              data. Tracker records (company, request type, dates, and optional notes) are stored server-side and scoped
              to an anonymous browser session.
            </p>
            <p>It does not perform automated breach matching, vulnerability scanning, or exploitation.</p>
            <p>It does not claim a company is non-compliant or doing something illegal. It reports observable facts and quotes.</p>
            <p>
              It does not see server-side conduct. A browser-observable consent check (if built) reports only what the
              browser sends and receives — an indicator, not proof.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">Correction path</CardTitle>
          </CardHeader>
          <CardContent className="text-sm leading-6 text-slate-600">
            <p>
              If you believe a registry record, live check, or quote is wrong, the source row and checked date are shown
              on every result so you can verify it. Registry corrections are handled by the CPPA; see the{" "}
              <a className="text-blue-700 hover:underline" href="https://cppa.ca.gov/data_broker_registry/" target="_blank" rel="noreferrer">
                registry page
              </a>
              . Live checks record the date and final URL at capture time and may change.
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
