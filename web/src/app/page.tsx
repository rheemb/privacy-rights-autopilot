import Image from "next/image";
import Link from "next/link";
import { ArrowRight, CalendarClock, CheckCircle2, Clock, FileText, Search, ShieldCheck } from "lucide-react";
import { LookupForm } from "@/components/lookup-form";
import { WhyChannelCarousel } from "@/components/why-channel-carousel";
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
          <div className="flex flex-col lg:pt-1">
            <Badge variant="default" className="w-fit">
              Fireworks Ultra-fast Buildathon · Indie
            </Badge>
            <h1 className="mt-4 text-4xl font-semibold tracking-tight text-slate-900 sm:text-5xl">
              Know your privacy rights. Find the real route.
            </h1>
            <p className="mt-4 max-w-lg text-base leading-7 text-slate-600">
              Evidence-backed requests for any company — with quoted sources, copy-ready letters, legal deadline
              clocks, and proof.
            </p>
            <a
              href="#why-now"
              className="mt-5 flex max-w-lg items-start gap-2.5 rounded-lg border border-amber-200 bg-amber-50/80 px-3 py-2.5 text-sm leading-5 text-amber-950 transition hover:border-amber-300 hover:bg-amber-50"
            >
              <CalendarClock aria-hidden="true" className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
              <span>
                <span className="font-semibold">Jan 1, 2027:</span> California&apos;s Opt Me Out Act takes effect —
                browsers must offer an opt-out signal.{" "}
                <span className="font-medium text-blue-700 underline underline-offset-2">Why this matters</span>
              </span>
            </a>
            <div className="mt-5 flex flex-wrap gap-2">
              <Badge variant="outline">CCPA/CPRA</Badge>
              <Badge variant="outline">GDPR templates</Badge>
              <Badge variant="outline">Evidence-backed</Badge>
              <Badge variant="outline">No auto-submit</Badge>
            </div>
            <div className="mt-5 flex items-start gap-2 text-sm leading-6 text-slate-500">
              <ShieldCheck aria-hidden="true" className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
              <span>
                Draft details stay in your browser. Tracker records are scoped to an anonymous session. No auto-submit.
              </span>
            </div>
          </div>
          <div className="space-y-3">
            <LookupForm />
            <WhyChannelCarousel />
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

      <section id="why-now" className="scroll-mt-20 border-y border-slate-200 bg-slate-50">
        <div className="mx-auto grid w-full max-w-6xl items-center gap-7 px-4 py-14 sm:px-6 md:grid-cols-2 md:gap-10 lg:px-8">
          <div className="max-w-xl">
            <div className="flex flex-wrap items-center gap-2">
              <p className="text-xs font-semibold uppercase tracking-widest text-blue-700">Why this matters now</p>
              <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-amber-800">
                From Jan 1, 2027
              </span>
            </div>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight text-slate-900 sm:text-3xl">
              Your rights matter more in the age of AI and always-on agents
            </h2>
            <p className="mt-3 text-base font-semibold leading-7 text-slate-900">
              A browser signal can express your opt-out. What if you need to see or delete your data?
            </p>
            <p className="mt-2 leading-7 text-slate-600">
              AI assistants, automated agents, and data brokers can collect, infer, and share more about us than ever.
              California&apos;s Opt Me Out Act makes it easier to send a browser signal asking websites not to sell or
              share your personal information — and Colorado already requires covered businesses to honor Global
              Privacy Control for certain opt-outs.
            </p>
            <p className="mt-3 leading-7 text-slate-600">
              When you want to see, delete, or correct your data, you may still need to contact the company directly.
              Privacy Rights Autopilot finds the published request channel, shows the source, and helps you follow up
              after you send the request.
            </p>
            <div className="mt-4">
              <a
                href="https://privacy.ca.gov/2026/01/californias-opt-me-out-act-your-privacy-just-got-easier/"
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 text-sm font-medium text-blue-700 hover:underline"
              >
                Learn about California&apos;s browser opt-out law{" "}
                <ArrowRight aria-hidden="true" className="h-3.5 w-3.5" />
              </a>
              <div className="mt-1.5 flex flex-wrap items-center gap-x-2.5 gap-y-1 text-xs text-slate-400">
                <a
                  href="https://cppa.ca.gov/pdf/20260101_ccpa_statute.pdf#page=19"
                  target="_blank"
                  rel="noreferrer"
                  className="font-medium text-slate-500 hover:text-slate-700 hover:underline"
                >
                  California statute (AB 566)
                </a>
                <span aria-hidden="true">·</span>
                <a
                  href="https://coag.gov/opt-out/"
                  target="_blank"
                  rel="noreferrer"
                  className="font-medium text-slate-500 hover:text-slate-700 hover:underline"
                >
                  Colorado AG — opt out
                </a>
              </div>
            </div>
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
