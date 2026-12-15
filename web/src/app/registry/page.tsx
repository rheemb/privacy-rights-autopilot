import { RegistryExplorer } from "@/components/registry-explorer";
import { Badge } from "@/components/ui/badge";

export const metadata = {
  title: "California Data Broker Publishing Index | Privacy Rights Autopilot",
};

export default function RegistryPage() {
  return (
    <div className="mx-auto w-full max-w-6xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="max-w-3xl">
        <Badge variant="default">Official CPPA registry + live link checks</Badge>
        <h1 className="mt-4 text-3xl font-semibold tracking-tight text-slate-900">
          California Data Broker Publishing Index
        </h1>
        <p className="mt-3 leading-7 text-slate-600">
          A factual view of what registered data brokers publish: rights-link health, contact completeness, and
          self-reported request metrics. Built from the official CPPA Data Broker Registry CSV. Not a legal compliance
          verdict.
        </p>
      </div>
      <div className="mt-8">
        <RegistryExplorer />
      </div>
    </div>
  );
}
