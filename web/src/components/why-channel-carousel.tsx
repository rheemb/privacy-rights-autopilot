"use client";

import Image from "next/image";
import { useState } from "react";
import { ArrowRight, ChevronLeft, ChevronRight } from "lucide-react";

const ITEMS = [
  {
    tag: "US · California",
    badgeClass: "bg-blue-50 text-blue-700",
    text: "In 2026, California reached a $1.8 million settlement with Lyft over allegations that riders could not opt out of data sales in the app.",
    source: "California Attorney General announcement",
    href: "https://oag.ca.gov/news/press-releases/privacy-rights-can%E2%80%99t-be-left-rearview-attorney-general-bonta-secures-18-million",
  },
  {
    tag: "US · California",
    badgeClass: "bg-blue-50 text-blue-700",
    text: "California's privacy agency fined data broker LocateSmarter $116,490 after it required part of a Social Security number before consumers could opt out of data sales.",
    source: "California Privacy Protection Agency decision",
    href: "https://privacy.ca.gov/2026/08/calprivacy-brings-first-action-against-a-data-broker-under-both-the-ccpa-and-delete-act/",
  },
  {
    tag: "EU · GDPR",
    badgeClass: "bg-indigo-50 text-indigo-700",
    text: "Ireland's Data Protection Commission fined Google €403 million over how it handled location data, saying users could have been unaware their location was used for ads or to infer interests.",
    source: "Irish Data Protection Commission decision",
    href: "https://dataprotection.ie/en/news-media/latest-news/data-protection-commission-fines-google-eu403-million-following-inquiry-googles-processing-location",
  },
] as const;

export function WhyChannelCarousel() {
  const [index, setIndex] = useState(0);
  const step = (delta: number) => setIndex((current) => (current + delta + ITEMS.length) % ITEMS.length);

  return (
    <aside aria-labelledby="privacy-route-context" className="rounded-xl border border-slate-200 bg-white p-3 sm:p-4">
      <div className="flex items-start gap-3 sm:gap-4">
        <Image
          src="/privacy-opt-out-illustration.webp"
          alt=""
          width={720}
          height={480}
          sizes="(min-width: 640px) 112px, 80px"
          className="aspect-[3/2] w-20 shrink-0 rounded-lg object-cover sm:w-28"
        />
        <div className="min-w-0 flex-1">
          <div className="flex items-start justify-between gap-2">
            <h2 id="privacy-route-context" className="text-sm font-semibold text-slate-900">
              Why finding the right channel matters
            </h2>
            <div className="flex shrink-0 items-center gap-1">
              <button
                type="button"
                onClick={() => step(-1)}
                aria-label="Previous example"
                className="flex h-6 w-6 items-center justify-center rounded-full border border-slate-200 text-slate-600 transition hover:border-slate-300 hover:bg-slate-50 hover:text-slate-900"
              >
                <ChevronLeft aria-hidden="true" className="h-3.5 w-3.5" />
              </button>
              <button
                type="button"
                onClick={() => step(1)}
                aria-label="Next example"
                className="flex h-6 w-6 items-center justify-center rounded-full border border-slate-200 text-slate-600 transition hover:border-slate-300 hover:bg-slate-50 hover:text-slate-900"
              >
                <ChevronRight aria-hidden="true" className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>

          {/* Stack all items in one grid cell so the card height stays stable while rotating. */}
          <div className="mt-1.5 grid" aria-live="polite">
            {ITEMS.map((item, i) => (
              <div
                key={item.href}
                aria-hidden={i !== index}
                className={`col-start-1 row-start-1 transition-opacity duration-200 ${
                  i === index ? "opacity-100" : "invisible opacity-0"
                }`}
              >
                <span
                  className={`inline-flex items-center rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide ${item.badgeClass}`}
                >
                  {item.tag}
                </span>
                <p className="mt-1.5 text-sm leading-5 text-slate-600">{item.text}</p>
                <a
                  href={item.href}
                  target="_blank"
                  rel="noreferrer"
                  tabIndex={i === index ? undefined : -1}
                  className="mt-2 inline-flex items-center gap-1 text-xs font-medium text-blue-700 hover:underline"
                >
                  {item.source} <ArrowRight aria-hidden="true" className="h-3 w-3" />
                </a>
              </div>
            ))}
          </div>

          <div className="mt-2 flex items-center gap-1.5">
            {ITEMS.map((item, i) => (
              <button
                key={item.href}
                type="button"
                onClick={() => setIndex(i)}
                aria-label={`Show example ${i + 1} of ${ITEMS.length}: ${item.tag}`}
                aria-current={i === index ? "true" : undefined}
                className={`h-1.5 rounded-full transition-all ${
                  i === index ? "w-4 bg-blue-600" : "w-1.5 bg-slate-300 hover:bg-slate-400"
                }`}
              />
            ))}
            <span className="ml-1 text-[10px] tabular-nums text-slate-400">
              {index + 1} / {ITEMS.length}
            </span>
          </div>
        </div>
      </div>
    </aside>
  );
}
