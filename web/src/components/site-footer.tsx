import Link from "next/link";

export function SiteFooter() {
  return (
    <footer className="no-print border-t border-slate-200 bg-white">
      <div className="mx-auto flex w-full max-w-6xl flex-col gap-3 px-4 py-8 text-sm text-slate-500 sm:px-6 lg:px-8">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="font-medium text-slate-700">Privacy Rights Autopilot</p>
          <div className="flex flex-wrap items-center gap-4">
            <Link href="/methodology" className="hover:text-slate-900">
              Methodology
            </Link>
            <a
              href="https://cppa.ca.gov/data_broker_registry/"
              target="_blank"
              rel="noreferrer"
              className="hover:text-slate-900"
            >
              CPPA registry
            </a>
            <a
              href="https://privacy.ca.gov/drop/"
              target="_blank"
              rel="noreferrer"
              className="hover:text-slate-900"
            >
              DROP
            </a>
          </div>
        </div>
        <p className="max-w-3xl text-xs leading-5">
          General information, not legal advice. Self-reported broker metrics come from the California Data Broker
          Registry. Publishing-health scores are a factual link-health and completeness heuristic, not a legal
          compliance verdict.
        </p>
      </div>
    </footer>
  );
}
