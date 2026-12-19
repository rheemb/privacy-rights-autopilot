"use client";

import { useEffect, useState } from "react";
import { Check, Copy, LockKeyhole, Pencil, Trash2 } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

const STORAGE_KEY = "pra-local-vault-v1";

interface VaultFields {
  fullName: string;
  email: string;
  address: string;
  accountEmail: string;
  ipAddress: string;
  cookieIds: string;
}

const EMPTY: VaultFields = {
  fullName: "",
  email: "",
  address: "",
  accountEmail: "",
  ipAddress: "",
  cookieIds: "",
};

function loadVault(): VaultFields {
  if (typeof window === "undefined") return EMPTY;
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return EMPTY;
    const parsed = JSON.parse(raw) as Partial<VaultFields>;
    return { ...EMPTY, ...parsed };
  } catch {
    return EMPTY;
  }
}

function fillLetter(letter: string, vault: VaultFields): string {
  const idParts = [
    vault.accountEmail,
    vault.ipAddress ? `IP: ${vault.ipAddress}` : "",
    vault.cookieIds ? `Cookie/device IDs: ${vault.cookieIds}` : "",
  ]
    .filter(Boolean)
    .join("; ");
  return letter
    .replaceAll("[Full name]", vault.fullName || "[Full name]")
    .replaceAll("[Email address]", vault.email || "[Email address]")
    .replaceAll("[Address]", vault.address || "[Address]")
    .replaceAll(
      "[Account email or other identifier, if applicable]",
      idParts || "[Account email or other identifier, if applicable]"
    );
}

export function LocalVaultLetter({ letter }: { letter: string }) {
  const [vault, setVault] = useState<VaultFields>(EMPTY);
  const [open, setOpen] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const timer = window.setTimeout(() => setVault(loadVault()), 0);
    return () => window.clearTimeout(timer);
  }, []);

  function update<K extends keyof VaultFields>(key: K, value: string) {
    setVault((prev) => ({ ...prev, [key]: value }));
  }

  function save() {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(vault));
    setOpen(false);
    toast.success("Saved locally in this browser only");
  }

  function clear() {
    window.localStorage.removeItem(STORAGE_KEY);
    setVault(EMPTY);
    setOpen(false);
    toast.success("Local details cleared");
  }

  const filled = fillLetter(letter, vault);
  const hasVault = Object.values(vault).some(Boolean);

  async function copyFilled() {
    try {
      await navigator.clipboard.writeText(filled);
      setCopied(true);
      toast.success("Filled letter copied");
      setTimeout(() => setCopied(false), 2000);
    } catch {
      toast.error("Could not copy to clipboard");
    }
  }

  return (
    <div className="mt-3 space-y-2">
      <div className="flex flex-wrap items-center gap-2">
        <Button variant="outline" size="sm" onClick={copyFilled}>
          {copied ? <Check className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
          Copy filled letter
        </Button>
        <Button variant="ghost" size="sm" onClick={() => setOpen((value) => !value)}>
          <Pencil className="h-3.5 w-3.5" />
          {hasVault ? "Edit local details" : "Fill details locally"}
        </Button>
        <span className="inline-flex items-center gap-1 text-[11px] text-slate-500">
          <LockKeyhole className="h-3 w-3" /> Stored only in this browser
        </span>
      </div>

      {open && (
        <div className="rounded-lg border border-blue-200 bg-blue-50/50 p-3">
          <p className="text-xs font-medium text-slate-700">
            Local-only details — never sent to our server. Leave blank to keep placeholders.
          </p>
          <div className="mt-2 grid gap-2 sm:grid-cols-2">
            <Input
              aria-label="Full name"
              placeholder="Full name"
              value={vault.fullName}
              onChange={(e) => update("fullName", e.target.value)}
            />
            <Input
              aria-label="Email address"
              placeholder="Email address"
              value={vault.email}
              onChange={(e) => update("email", e.target.value)}
            />
            <Input
              aria-label="Address"
              placeholder="Address (optional)"
              value={vault.address}
              onChange={(e) => update("address", e.target.value)}
            />
            <Input
              aria-label="Account email"
              placeholder="Account email (optional)"
              value={vault.accountEmail}
              onChange={(e) => update("accountEmail", e.target.value)}
            />
            <Input
              aria-label="IP address"
              placeholder="IP address (optional)"
              value={vault.ipAddress}
              onChange={(e) => update("ipAddress", e.target.value)}
            />
            <Input
              aria-label="Cookie or device IDs"
              placeholder="Cookie / device IDs (optional)"
              value={vault.cookieIds}
              onChange={(e) => update("cookieIds", e.target.value)}
            />
          </div>
          <div className="mt-2 flex flex-wrap gap-2">
            <Button size="sm" onClick={save}>
              Save locally
            </Button>
            <Button variant="outline" size="sm" onClick={clear}>
              <Trash2 className="h-3.5 w-3.5" /> Clear
            </Button>
          </div>
        </div>
      )}

      <pre className="whitespace-pre-wrap rounded-md bg-slate-50 p-3 font-mono text-xs leading-5 text-slate-700">
        {filled}
      </pre>
    </div>
  );
}
