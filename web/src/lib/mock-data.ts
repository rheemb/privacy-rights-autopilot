export type RequestStatus = "verified" | "unverified" | "conflict" | "saved";

export interface EvidenceItem {
  sourceUrl: string;
  sourceType: string;
  quote: string;
  checkedAt: string;
}

export interface RequestResult {
  type: string;
  label: string;
  status: RequestStatus;
  routeType: "email" | "web_form" | "toggle" | "registry" | "none";
  routeValue?: string;
  routeLabel?: string;
  confidence: "high" | "medium" | "low";
  evidence: EvidenceItem[];
  letter?: string;
  steps?: string[];
  officialPrivacyPage?: string;
  saved?: boolean;
  savedCheckedAt?: string;
  conflictNote?: string;
  llmAssisted?: boolean;
}

export interface AgentStep {
  name: string;
  status: "queued" | "running" | "done" | "failed";
  ms?: number;
  detail: string;
}

export interface RegistryMock {
  registered: boolean;
  name: string;
  health: number | null;
  dropCovered: boolean;
  brokerId?: string | null;
  metrics: {
    fulfillmentRate: number | null;
    denialRate: number | null;
    medianDays: number | null;
    deleteTotal: number | null;
  };
}

export interface BrokerMetric {
  delete_total: number | null;
  delete_whole?: number | null;
  delete_denied: number | null;
  delete_median_days: number | null;
  optout_total?: number | null;
  fulfillment_rate: number | null;
  denial_rate: number | null;
}

export interface BrokerRow {
  broker_id: string;
  year?: number;
  name: string;
  dba?: string | null;
  website: string | null;
  website_domain: string | null;
  email?: string | null;
  phone?: string | null;
  city?: string | null;
  state?: string | null;
  country?: string | null;
  rights_url: string | null;
  rights_url_bare?: boolean;
  rights_is_homepage?: boolean;
  email_domain_mismatch?: boolean;
  categories: string[];
  sold_to: string[];
  regulated?: string[];
  drop_covered?: boolean;
  rights_status: number | null;
  website_status?: number | null;
  checked_at: string | null;
  publishing_health: { total: number; subscores: Record<string, number> } | null;
  metrics: BrokerMetric;
}

export interface RegistrySummary {
  year?: number;
  total_brokers: number;
  rights_urls_homepage: number;
  rights_urls_bare: number;
  email_domain_mismatch: number;
  high_denial_brokers: number;
  slow_response_brokers: number;
  delete_requests_total: number;
  optout_requests_total: number;
  audited_brokers: number;
  broken_rights_links: number;
  last_audit_at: string | null;
}

export const mockAgents: AgentStep[] = [
  { name: "Home crawl", status: "done", ms: 210, detail: "14 links found" },
  { name: "Policy crawl", status: "done", ms: 480, detail: "2 pages, 1 PDF" },
  { name: "Sitemap", status: "done", ms: 90, detail: "privacy path found" },
  { name: "Wayback", status: "done", ms: 320, detail: "snapshot available" },
  { name: "Registry match", status: "done", ms: 12, detail: "registered broker" },
  { name: "Extract", status: "done", ms: 840, detail: "2 route candidates" },
  { name: "Verify", status: "done", ms: 180, detail: "both routes live" },
  { name: "Letter", status: "done", ms: 620, detail: "draft ready" },
];

export const mockRequests: RequestResult[] = [
  {
    type: "know",
    label: "Right to know",
    status: "verified",
    routeType: "email",
    routeValue: "privacy@acme.com",
    confidence: "high",
    evidence: [
      {
        sourceUrl: "https://acme.com/privacy-policy",
        sourceType: "Privacy policy",
        quote: "You may submit a request to know by emailing privacy@acme.com.",
        checkedAt: "Dec 15, 2026",
      },
    ],
    letter:
      "To: privacy@acme.com\nSubject: Request to Know — California Consumer Privacy Act\n\nDear Privacy Team,\n\nI am a California resident. Under the CCPA/CPRA, I request that you disclose the categories and specific pieces of personal information you have collected about me, the sources, the purposes, and the categories of third parties with whom you share it.\n\nPlease confirm receipt within 10 business days and respond within 45 calendar days.\n\nSincerely,\n[Full name]\n[Email address]",
  },
  {
    type: "delete",
    label: "Delete",
    status: "verified",
    routeType: "web_form",
    routeValue: "https://acme.com/privacy/request",
    confidence: "high",
    evidence: [
      {
        sourceUrl: "https://acme.com/privacy-policy",
        sourceType: "Privacy policy",
        quote: "To request deletion of your personal information, use our online request form.",
        checkedAt: "Dec 15, 2026",
      },
    ],
    steps: ["Open the request form", "Choose 'Delete my personal information'", "Fill in your details and submit"],
  },
  {
    type: "correct",
    label: "Correct",
    status: "unverified",
    routeType: "none",
    confidence: "low",
    evidence: [],
    officialPrivacyPage: "https://acme.com/privacy-policy",
  },
  {
    type: "optout",
    label: "Opt out of sale/share",
    status: "verified",
    routeType: "toggle",
    routeLabel: '"Your Privacy Choices"',
    routeValue: "https://acme.com/your-privacy-choices",
    confidence: "high",
    evidence: [
      {
        sourceUrl: "https://acme.com/",
        sourceType: "Footer link",
        quote: "Your Privacy Choices",
        checkedAt: "Dec 15, 2026",
      },
    ],
    steps: [
      "Open 'Your Privacy Choices'",
      "Toggle 'Do Not Sell or Share My Personal Information'",
      "Confirm and save your choice",
    ],
  },
];

export const mockLookup = {
  domain: "acme.com",
  jurisdiction: "California (CCPA/CPRA)",
  checkedAt: "Dec 15, 2026",
  agents: mockAgents,
  requests: mockRequests,
  registry: {
    registered: true,
    name: "Acme Data LLC",
    health: 70,
    dropCovered: true,
    metrics: {
      fulfillmentRate: 0.82,
      denialRate: 0.12,
      medianDays: 4,
      deleteTotal: 1200,
    },
  } satisfies RegistryMock,
};

export const mockSummary: RegistrySummary = {
  year: 2026,
  total_brokers: 625,
  rights_urls_homepage: 166,
  rights_urls_bare: 132,
  email_domain_mismatch: 139,
  high_denial_brokers: 46,
  slow_response_brokers: 8,
  delete_requests_total: 58035883,
  optout_requests_total: 98816914,
  audited_brokers: 0,
  broken_rights_links: 0,
  last_audit_at: null,
};

export const mockBrokers: BrokerRow[] = [
  {
    broker_id: "acme-data",
    year: 2026,
    name: "Acme Data LLC",
    dba: "Acme Data",
    website: "https://acme-data.example",
    website_domain: "acme-data.example",
    email: "privacy@acme-data.example",
    city: "San Francisco",
    state: "CA",
    country: "United States",
    rights_url: "https://acme-data.example/privacy",
    rights_url_bare: false,
    rights_is_homepage: false,
    email_domain_mismatch: false,
    categories: ["Precise geolocation"],
    sold_to: ["GenAI developer"],
    regulated: [],
    drop_covered: true,
    rights_status: 200,
    website_status: 200,
    checked_at: "2026-12-15T12:00:00Z",
    publishing_health: {
      total: 70,
      subscores: {
        rights_url_resolves_200: 30,
        rights_language_found: 0,
        email_present: 15,
        email_domain_matches: 10,
        website_resolves: 10,
        dedicated_rights_path: 10,
      },
    },
    metrics: {
      delete_total: 1200,
      delete_whole: 984,
      delete_denied: 144,
      delete_median_days: 4,
      optout_total: 2400,
      fulfillment_rate: 0.82,
      denial_rate: 0.12,
    },
  },
  {
    broker_id: "beta-metrics",
    year: 2026,
    name: "Beta Metrics Inc",
    website: "https://beta-metrics.example",
    website_domain: "beta-metrics.example",
    email: "privacy@beta-metrics.example",
    city: "Austin",
    state: "TX",
    country: "United States",
    rights_url: "https://beta-metrics.example",
    rights_url_bare: false,
    rights_is_homepage: true,
    email_domain_mismatch: false,
    categories: ["Precise geolocation", "Biometric data"],
    sold_to: ["Foreign actor"],
    regulated: [],
    drop_covered: true,
    rights_status: 200,
    website_status: 200,
    checked_at: "2026-12-15T12:00:00Z",
    publishing_health: {
      total: 35,
      subscores: {
        rights_url_resolves_200: 30,
        rights_language_found: 0,
        email_present: 15,
        email_domain_matches: 0,
        website_resolves: 0,
        dedicated_rights_path: 0,
      },
    },
    metrics: {
      delete_total: 840,
      delete_whole: 504,
      delete_denied: 294,
      delete_median_days: 18,
      optout_total: 900,
      fulfillment_rate: 0.6,
      denial_rate: 0.35,
    },
  },
  {
    broker_id: "gamma-holdings",
    year: 2026,
    name: "Gamma Holdings",
    website: "https://gamma-holdings.example",
    website_domain: "gamma-holdings.example",
    email: "privacy@gamma-mail.example",
    city: "New York",
    state: "NY",
    country: "United States",
    rights_url: "https://gamma-holdings.example/rights",
    rights_url_bare: true,
    rights_is_homepage: false,
    email_domain_mismatch: true,
    categories: ["Minors' data", "Government IDs"],
    sold_to: ["Law enforcement"],
    regulated: ["FCRA"],
    drop_covered: true,
    rights_status: 404,
    website_status: 200,
    checked_at: "2026-12-15T12:00:00Z",
    publishing_health: {
      total: 10,
      subscores: {
        rights_url_resolves_200: 0,
        rights_language_found: 0,
        email_present: 15,
        email_domain_matches: 0,
        website_resolves: 0,
        dedicated_rights_path: 0,
      },
    },
    metrics: {
      delete_total: 240,
      delete_whole: 98,
      delete_denied: 132,
      delete_median_days: 52,
      optout_total: 400,
      fulfillment_rate: 0.41,
      denial_rate: 0.55,
    },
  },
  {
    broker_id: "delta-insights",
    year: 2026,
    name: "Delta Insights",
    website: "https://delta-insights.example",
    website_domain: "delta-insights.example",
    email: "privacy@delta-insights.example",
    city: "Sacramento",
    state: "CA",
    country: "United States",
    rights_url: "https://delta-insights.example/privacy-rights",
    rights_url_bare: false,
    rights_is_homepage: false,
    email_domain_mismatch: false,
    categories: ["Account logins"],
    sold_to: ["Federal government"],
    regulated: [],
    drop_covered: true,
    rights_status: 200,
    website_status: 200,
    checked_at: "2026-12-15T12:00:00Z",
    publishing_health: {
      total: 100,
      subscores: {
        rights_url_resolves_200: 30,
        rights_language_found: 25,
        email_present: 15,
        email_domain_matches: 10,
        website_resolves: 10,
        dedicated_rights_path: 10,
      },
    },
    metrics: {
      delete_total: 5000,
      delete_whole: 4750,
      delete_denied: 100,
      delete_median_days: 2,
      optout_total: 6000,
      fulfillment_rate: 0.95,
      denial_rate: 0.02,
    },
  },
];
