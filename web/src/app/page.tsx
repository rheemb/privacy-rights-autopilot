import Image from "next/image";
import Link from "next/link";
import { ArrowRight, CheckCircle2, Clock, FileText, Search, ShieldCheck } from "lucide-react";
import { LookupForm } from "@/components/lookup-form";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const steps = [
  {
    icon: Search,
    title: "Find the real route",
    text: "Parallel agents crawl the footer, privacy policy, sitemap, PDFs, and archived pages — with verbatim quotes and honest failures.",
  },
  {
    icon: FileText,
    title: "Draft the request",
    text: "Get a copy-ready CCPA or GDPR request letter with placeholders. You fill in details locally and submit through the official channel.",
  },
  {
    icon: Clock,
    title: "Track and prove",
    text: "Mark it sent, see the legal clock, generate an escalation draft if ignored, and export the evidence trail as a PDF.",
  },
];

const stats = [
  { label: "Registered brokers", value: "625", note: "2026 CPPA registry" },
  { label: "Rights link is homepage", value: "166", note: "not a dedicated rights page" },
  { label: "High self-reported denial", value: "46", note: "≥50 delete requests, >50% denied" },
  { label: "Slow self-reported response", value: "8", note: "median >45 days" },
];

export default function Home() {
  return (
    <div>
      <section className="relative overflow-hidden border-b border-slate-200 bg-gradient-to-b from-white to-slate-50">
        <div className="mx-auto grid w-full max-w-6xl gap-8 px-4 py-10 sm:px-6 lg:grid-cols-[1.05fr_0.95fr] lg:px-8 lg:py-14">
          <div className="flex flex-col justify-center">
            <Badge variant="default" className="w-fit">
              Fireworks Ultra-fast Buildathon · Indie
            </Badge>
            <h1 className="mt-4 text-4xl font-semibold tracking-tight text-slate-900 sm:text-5xl">
              Know your privacy rights. Find the real route.
            </h1>
            <p className="mt-4 max-w-xl text-lg leading-8 text-slate-600">
              Evidence-backed requests for any company — with quoted sources, copy-ready letters, legal deadline
              clocks, and proof.
            </p>
            <div className="mt-5 flex flex-wrap gap-2">
              <Badge variant="outline">CCPA/CPRA</Badge>
              <Badge variant="outline">GDPR templates</Badge>
              <Badge variant="outline">Evidence-backed</Badge>
              <Badge variant="outline">No auto-submit</Badge>
            </div>
            <div className="mt-6 flex items-center gap-2 text-sm text-slate-500">
              <ShieldCheck className="h-4 w-4 text-emerald-600" />
              Draft details stay in your browser. Tracker records are scoped to an anonymous session. No auto-submit.
            </div>
          </div>
          <div className="space-y-3">
            <LookupForm />
            <aside
              aria-labelledby="privacy-route-context"
              className="flex items-start gap-3 rounded-xl border border-slate-200 bg-white p-3 sm:gap-4 sm:p-4"
            >
              <Image
                src="/privacy-opt-out-illustration.webp"
                alt=""
                width={720}
                height={480}
                sizes="(min-width: 640px) 112px, 80px"
                className="aspect-[3/2] w-20 shrink-0 rounded-lg object-cover sm:w-28"
              />
              <div>
                <h2 id="privacy-route-context" className="text-sm font-semibold text-slate-900">
                  Why finding the right channel matters
                </h2>
                <p className="mt-1 text-sm leading-5 text-slate-600">
                  In 2026, California reached a $1.8 million settlement with Lyft over allegations that riders could
                  not opt out of data sales in the app.
                </p>
                <a
                  href="https://oag.ca.gov/news/press-releases/privacy-rights-can%E2%80%99t-be-left-rearview-attorney-general-bonta-secures-18-million"
                  className="mt-2 inline-flex items-center gap-1 text-xs font-medium text-blue-700 hover:underline"
                >
                  California Attorney General announcement <ArrowRight aria-hidden="true" className="h-3 w-3" />
                </a>
              </div>
            </aside>
          </div>
        </div>
      </section>

      <section className="mx-auto w-full max-w-6xl px-4 py-14 sm:px-6 lg:px-8">
        <div className="max-w-2xl">
          <p className="text-xs font-semibold uppercase tracking-widest text-blue-700">How it works</p>
          <h2 className="mt-2 text-2xl font-semibold tracking-tight text-slate-900">
            From buried link to evidence-backed next step
          </h2>
        </div>
        <div className="mt-8 grid gap-4 md:grid-cols-3">
          {steps.map((step, index) => (
            <Card key={step.title}>
              <CardHeader className="pb-2">
                <div className="flex items-center gap-2">
                  <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-50 text-blue-700">
                    <step.icon className="h-4 w-4" />
                  </span>
                  <span className="text-xs font-medium text-slate-400">0{index + 1}</span>
                </div>
                <CardTitle className="mt-3 text-base">{step.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm leading-6 text-slate-600">{step.text}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      <section className="border-y border-slate-200 bg-slate-50">
        <div className="mx-auto grid w-full max-w-6xl items-center gap-7 px-4 py-14 sm:px-6 md:grid-cols-2 md:gap-10 lg:px-8">
          <div className="max-w-xl">
            <p className="text-xs font-semibold uppercase tracking-widest text-blue-700">Why this matters now</p>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight text-slate-900 sm:text-3xl">
              Your rights matter more in the age of AI and always-on agents
            </h2>
            <p className="mt-3 leading-7 text-slate-600">
              AI assistants, automated agents, and data brokers can collect, infer, and share more about us than ever —
              often before we notice. Privacy laws like CCPA/CPRA and GDPR give you real rights over that data, but
              exercising them still starts with finding the right form, email, or toggle buried on a company&apos;s site.
            </p>
            <p className="mt-3 leading-7 text-slate-600">
              Privacy Rights Autopilot finds that published channel, shows the exact source and wording, drafts your
              request, and tracks the legal deadline once you send it — so a busy week does not cost you your rights.
            </p>
            <ul className="mt-4 space-y-2 text-sm leading-6 text-slate-700">
              {[
                "Verified routes with quotes and checked dates — or an honest “could not verify”",
                "Copy-ready CCPA and GDPR letters you submit through the official channel",
                "Deadline tracking, escalation drafts, and a PDF evidence trail",
              ].map((item) => (
                <li key={item} className="flex gap-2">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>
          <Image
            src="/why-now-ai-privacy-officer.svg"
            alt="A gender-neutral AI privacy officer reviews a document as streams of data flow out of an open laptop"
            width={960}
            height={640}
            unoptimized
            sizes="(min-width: 1024px) 480px, (min-width: 768px) 45vw, 92vw"
            className="h-auto w-full max-w-[30rem] rounded-2xl md:justify-self-end"
          />
        </div>
      </section>

      <section className="border-y border-slate-200 bg-white">
        <div className="mx-auto w-full max-w-6xl px-4 py-14 sm:px-6 lg:px-8">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div className="max-w-2xl">
              <p className="text-xs font-semibold uppercase tracking-widest text-blue-700">Data product</p>
              <h2 className="mt-2 text-2xl font-semibold tracking-tight text-slate-900">
                California Data Broker Publishing Index
              </h2>
              <p className="mt-3 text-slate-600">
                A factual view of what registered data brokers publish: rights-link health, contact completeness, and
                self-reported request metrics. Built from the official CPPA registry CSV.
              </p>
            </div>
            <Button asChild>
              <Link href="/registry">
                Explore the index <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
          </div>
          <div className="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {stats.map((stat) => (
              <Card key={stat.label}>
                <CardContent className="p-4">
                  <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{stat.label}</p>
                  <p className="mt-1 text-2xl font-semibold text-slate-900">{stat.value}</p>
                  <p className="mt-0.5 text-xs text-slate-500">{stat.note}</p>
                </CardContent>
              </Card>
            ))}
          </div>
          <p className="mt-4 text-xs text-slate-500">
            Self-reported metrics come from broker filings. Publishing health is a link-health and completeness
            heuristic, not a legal compliance verdict.
          </p>
        </div>
      </section>

      <section className="mx-auto w-full max-w-6xl px-4 py-14 sm:px-6 lg:px-8">
        <div className="grid gap-4 md:grid-cols-3">
          {[
            {
              title: "Any company, not a fixed list",
              text: "Agents look for published routes on the open web, including companies outside request catalogs.",
            },
            {
              title: "Deadlines and escalation",
              text: "CCPA/CPRA and GDPR clocks are tracked after you mark a request as sent. Missed deadlines get a follow-up and complaint draft.",
            },
            {
              title: "Proof, not promises",
              text: "Every recommendation carries its source URL, verbatim quote, and checked date. If nothing verifies, the tool says so.",
            },
          ].map((item) => (
            <div key={item.title} className="flex gap-3">
              <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" />
              <div>
                <h3 className="font-medium text-slate-900">{item.title}</h3>
                <p className="mt-1 text-sm leading-6 text-slate-600">{item.text}</p>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
