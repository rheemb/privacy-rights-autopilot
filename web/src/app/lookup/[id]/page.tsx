import { LookupLive } from "@/components/lookup-live";

export const dynamic = "force-dynamic";

export default async function LookupPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ requests?: string; jurisdiction?: string }>;
}) {
  const { id } = await params;
  const sp = await searchParams;
  let domain = id === "demo" ? "acme.com" : id;
  try {
    domain = decodeURIComponent(domain);
  } catch {
    // keep raw id
  }
  const selected = (sp.requests ?? "know,optout").split(",").filter(Boolean);
  const jurisdiction = sp.jurisdiction === "EU" ? "EU" : "CA";
  const requests = selected.length ? selected : ["know", "optout"];
  return (
    <LookupLive
      key={`${domain}|${requests.join(",")}|${jurisdiction}`}
      domain={domain}
      requests={requests}
      jurisdiction={jurisdiction}
    />
  );
}
