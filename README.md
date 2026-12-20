# Privacy Rights Autopilot

[Try the live app](https://ca-privacy-rights.vercel.app/) · [Browse the California Data Broker Index](https://ca-privacy-rights.vercel.app/registry)

A person who wants to see, delete, or opt out of the use of their data has to find the right company form or email, figure out what to send, and remember when a reply is due. Privacy Rights Autopilot finds the published request channel, shows the evidence, and helps them follow through. The registry index covers 625 California data brokers.

## How it works

```mermaid
flowchart TD
    A[Enter a company domain and choose a privacy request] --> B[Check company policies and published contact channels]
    B --> C{Can the app verify a route?}
    C -->|Yes| D[Show the route, source quote, and draft or next steps]
    C -->|No| E[Explain what could not be verified]
    D --> F[Send the request through the company channel]
    F --> G[Mark as sent and track the response deadline]
```

## Try it

1. Look up `walmart.com` on the live site.
2. Open a verified result to see the source quote and preview the request draft.
3. For the demo, select **Mark as sent** and open **Tracker** to see the deadline. You can also export the lookup as a PDF.

Draft details stay in your browser. Tracker records are stored on the server and scoped to an anonymous browser session. The app gives general information and leaves submission to you.

## Buildathon

Solo Indie entry for the Fireworks Ultra-fast Buildathon. I used OpenCode with Fireworks Nexus Auto to build the registry audit worker, which checks broker websites and published privacy rights links.

[Methodology](https://ca-privacy-rights.vercel.app/methodology) · [Deployment notes](docs/deployment.md)
