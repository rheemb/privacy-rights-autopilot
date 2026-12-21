"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, Globe2, LockKeyhole } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Checkbox } from "@/components/ui/checkbox";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";

const REQUEST_OPTIONS = [
  { value: "know", label: "Right to know" },
  { value: "delete", label: "Delete" },
  { value: "correct", label: "Correct" },
  { value: "optout", label: "Opt out of sale/share" },
];

export function LookupForm() {
  const router = useRouter();
  const [domain, setDomain] = useState("");
  const [requests, setRequests] = useState<string[]>(["know", "optout"]);
  const [jurisdiction, setJurisdiction] = useState("CA");

  function toggle(value: string) {
    setRequests((prev) =>
      prev.includes(value) ? (prev.length === 1 ? prev : prev.filter((v) => v !== value)) : [...prev, value]
    );
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    const clean =
      domain
        .trim()
        .replace(/^https?:\/\//, "")
        .replace(/\/.*$/, "") || "acme.com";
    const params = new URLSearchParams({ requests: requests.join(","), jurisdiction });
    router.push(`/lookup/${encodeURIComponent(clean)}?${params.toString()}`);
  }

  return (
    <Card className="border-slate-200 shadow-md">
      <CardContent className="p-5 sm:p-6">
        <form onSubmit={onSubmit} className="space-y-4">
          <div>
            <label htmlFor="domain" className="mb-1.5 block text-sm font-medium text-slate-700">
              Company domain
            </label>
            <div className="relative">
              <Globe2 className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <Input
                id="domain"
                value={domain}
                onChange={(e) => setDomain(e.target.value)}
                placeholder="acme.com"
                className="pl-9"
                autoComplete="off"
              />
            </div>
            <div className="mt-2 flex items-center gap-2 text-xs text-slate-500">
              <span>Try:</span>
              {["acme.com", "adobe.com", "walmart.com"].map((example) => (
                <button
                  key={example}
                  type="button"
                  onClick={() => setDomain(example)}
                  className="rounded-md border border-slate-200 px-2 py-0.5 font-mono text-[11px] text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>

          <div>
            <p className="mb-2 text-sm font-medium text-slate-700">Requests</p>
            <div className="grid grid-cols-2 gap-2">
              {REQUEST_OPTIONS.map((option) => (
                <label
                  key={option.value}
                  className="flex cursor-pointer items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700 transition-colors hover:bg-slate-50"
                >
                  <Checkbox
                    checked={requests.includes(option.value)}
                    onChange={() => toggle(option.value)}
                  />
                  {option.label}
                </label>
              ))}
            </div>
          </div>

          <div>
            <label htmlFor="jurisdiction" className="mb-1.5 block text-sm font-medium text-slate-700">
              Jurisdiction
            </label>
            <Select id="jurisdiction" value={jurisdiction} onChange={(e) => setJurisdiction(e.target.value)}>
              <option value="CA">California (CCPA/CPRA)</option>
              <option value="EU">European Union (GDPR)</option>
            </Select>
            <p className="mt-1.5 text-xs text-slate-500">
              Official guidance:{" "}
              {jurisdiction === "EU" ? (
                <a
                  href="https://www.edpb.europa.eu/sme/be-compliant/respect-individuals-rights_en"
                  target="_blank"
                  rel="noreferrer"
                  className="text-blue-700 hover:underline"
                >
                  European Data Protection Board — individual rights
                </a>
              ) : (
                <a
                  href="https://cppa.ca.gov/faq"
                  target="_blank"
                  rel="noreferrer"
                  className="text-blue-700 hover:underline"
                >
                  California Privacy Protection Agency — consumer FAQ
                </a>
              )}
            </p>
          </div>

          <Button type="submit" size="lg" className="w-full">
            Find my privacy route
            <ArrowRight className="h-4 w-4" />
          </Button>

          <p className="flex items-start gap-1.5 text-xs leading-5 text-slate-500">
            <LockKeyhole className="mt-0.5 h-3.5 w-3.5 shrink-0" />
            We never ask for your personal information. You fill in details locally and submit through the official
            channel.
          </p>
        </form>
      </CardContent>
    </Card>
  );
}
