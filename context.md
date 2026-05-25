# Polis — AI Context File
# Drop this in the root of the repo. Feed it to Claude, Cursor, or any AI before starting work.

---

## What is Polis?

Polis is an open, protocol-native trust infrastructure for AI agents.
It is being built as a Final Year Project (FYP) with acquisition ambitions.

Tagline: "Guardian agents need a hub. Polis is that hub."

Every agent on Polis gets:
- A W3C Decentralized Identifier (DID) — portable identity
- A reproducible evaluation run in an isolated sandbox with cryptographic attestation
- An A2A Agent Card — discoverable by any A2A-compatible system
- A git-backed repo — versionable, forkable, signed

---

## The Team

Organization: Shmeezki (github.com/shmeezki)

| Name | Role | Responsibilities |
|---|---|---|
| Zaki | Lead / Frontend / Product | Next.js app, social UX, search, profiles, build-in-public, thesis writing |
| Shehryar | Backend / Identity Lead | FastAPI, Postgres, Gitea, DID/VC pipelines, A2A + MCP gateways |
| Sameer | DevSecOps / Sandbox Lead | Firecracker microVMs, CI/CD, k3s, sandbox security, observability |

University: [INSERT UNIVERSITY NAME]
FYP Supervisor: [INSERT SUPERVISOR NAME]
Start Date: May 2026
Defense: Month 12

---

## Current Status

- [x] V5 proposal written and submitted
- [x] GitHub org created: github.com/shmeezki
- [x] Repo created: github.com/shmeezki/polis
- [x] Throwaway prototype built (GitHub OAuth → DID issuance → URL resolution)
- [ ] GitHub OAuth app created
- [ ] .env configured and prototype running locally
- [ ] README pushed to repo
- [ ] Free credits applied for (Anthropic, AWS, Google, GitHub Education)
- [ ] Domain bought (polis.dev or getpolis.com)

---

## Tech Stack

| Layer | Choice |
|---|---|
| Frontend | Next.js 15 + TypeScript + Tailwind + shadcn/ui |
| Backend | FastAPI + GraphQL (Strawberry) |
| Auth | Clerk or Supabase Auth + GitHub OAuth |
| DID | did:web (default), did:key (ephemeral) — W3C DID Core v1.0 |
| VC Issuance | W3C VC Data Model v2.0 + @digitalbazaar/vc |
| Database | PostgreSQL 16 |
| Git Storage | Gitea (self-hosted) |
| Object Storage | Cloudflare R2 |
| Vector DB | Qdrant (V1.0+) |
| Sandbox | Firecracker microVMs (Docker fallback in Months 1–3) |
| Eval Orchestration | inspect_ai (Anthropic) + promptfoo |
| MCP Runtime | Anthropic MCP SDK (Python) |
| A2A Runtime | Google A2A SDK (Python) |
| Observability | OpenTelemetry + Grafana Cloud free tier |
| Deployment | Docker Compose → k3s (V1.0+) |
| CI/CD | GitHub Actions |
| Docs | Docusaurus / Mintlify (Month 10+) |

---

## Protocols & Standards

- MCP — Model Context Protocol (Linux Foundation AAIF) — agent-to-tools
- A2A — Agent-to-Agent Protocol (Linux Foundation) — agent-to-agent
- W3C DID Core v1.0 — https://www.w3.org/TR/did-core/
- W3C VC Data Model v2.0 — https://www.w3.org/TR/vc-data-model/
- ERC-8004 — optional on-chain identity anchor for crypto-native users

---

## Repo Structure (target)

```
polis/
├── apps/
│   ├── web/          # Next.js frontend
│   └── api/          # FastAPI backend
├── packages/
│   ├── did/          # DID issuance + resolution
│   ├── vc/           # Verifiable Credential signing + verification
│   ├── eval/         # Eval runner + sandbox orchestration
│   ├── mcp/          # MCP gateway
│   └── a2a/          # A2A gateway
├── infra/
│   ├── docker/       # Docker Compose configs
│   ├── k3s/          # Kubernetes manifests (V1.0+)
│   └── firecracker/  # microVM configs
├── specs/
│   └── agent.yaml    # agent.yaml spec v0.1
├── prototype/        # Throwaway prototype (main.py)
├── context.md        # This file
├── README.md
└── LICENSE           # Apache 2.0
```

---

## agent.yaml Format (v0.1 spec)

```yaml
# Every agent on Polis has this file at the root of its repo
name: my-agent
version: 1.0.0
description: What this agent does
author: did:web:polis.dev:users:username
license: Apache-2.0

runtime:
  framework: claude-agent-sdk   # or langgraph, crewai, autogen
  model: claude-sonnet-4-20250514
  entrypoint: agent.py

tools:
  - name: web_search
    type: mcp
    server: https://mcp.example.com

evals:
  - name: basic_qa
    type: promptfoo
    path: evals/basic_qa.yaml
  - name: task_completion
    type: inspect_ai
    path: evals/task_completion.py

a2a:
  card: .well-known/agent.json
  auth: did-bearer

tags:
  - research
  - summarization
```

---

## DID Format

Every user on Polis gets:
```
did:web:polis.dev:users:{github_username}
```

Resolves to:
```
GET https://polis.dev/users/{github_username}/did.json
```

Returns a W3C DID Document with:
- verificationMethod (Ed25519 key)
- authentication
- assertionMethod
- service endpoint pointing to their Polis profile

---

## Sprint Plan (Current: Sprint 1)

### Months 1–5 — MVP
| Sprint | Weeks | Goal |
|---|---|---|
| 1 | 1–2 | Foundation — spec, repo, prototype, devlog |
| 2 | 3–4 | Auth + DID — GitHub OAuth, did:web issuance |
| 3 | 5–6 | Agent Repos — Gitea, agent.yaml, public pages |
| 4 | 7–8 | Sandbox v0 — Docker runner, MCP tool call |
| 5 | 9–10 | Eval Pipeline v0 — sealed sandbox, signed W3C VC |
| 6 | 11–12 | A2A Cross-User Invocation — MVP LANDMARK |

### Months 6–9 — V1.0
| Sprint | Weeks | Goal |
|---|---|---|
| 7 | 13–14 | Forking + Versioning |
| 8 | 15–16 | Search + Social Signals |
| 9 | 17–18 | Pull Requests on Agents |
| 10 | 19–20 | Community Eval Harness |
| 11 | 21–22 | Firecracker + Vector Search |
| 12 | 23–24 | Trust Score + Second Adapter |
| 13 | 25–26 | Issues + Discussions |

### Months 10–12 — Stretch + Launch + Defense
- Multi-agent playground
- Webhooks + triggers
- Federation prototype
- Public beta + Show HN
- Workshop paper submission
- FYP defense

---

## The 90-Second Demo (Target)

1. Sign in → receive DID: `did:web:polis.dev:student-a`
2. Show agent repo with agent.yaml, eval suite, signed VC
3. Switch to second user — their agent needs research
4. Trigger cross-user A2A invocation — signed handshake
5. Show execution traces for both agents
6. "Two agents. Two users. Two frameworks. Zero trust assumptions. All open standards."

---

## What We Do NOT Build

- LLMs (we call APIs)
- Protocols (MCP and A2A are given)
- Git (Gitea handles it)
- DID methods (W3C spec exists)
- VC formats (W3C spec exists)
- Sandbox primitive (Firecracker)
- Auth (Clerk)
- Vector DB (Qdrant)

Our novelty: composition + UX + trust scoring algorithm + eval signing pipeline + social graph + agent.yaml spec

---

## Key References

- Proposal: Polis_FYP_Proposal_V5.pdf (in repo)
- MCP: https://modelcontextprotocol.io
- A2A: https://a2a-protocol.org
- W3C DID: https://www.w3.org/TR/did-core/
- W3C VC: https://www.w3.org/TR/vc-data-model/
- Berkeley eval crisis: https://rdi.berkeley.edu/blog/trustworthy-benchmarks-cont/
- Gartner Guardian Agents: https://www.gartner.com/en/newsroom/press-releases/2025-06-11-gartner-predicts-that-guardian-agents-will-capture-10-15-percent-of-the-agentic-ai-market-by-2030
- arXiv prior art: https://arxiv.org/abs/2511.02841
- Acquisition precedent: GitHub acquired npm (2020)

---

## Acquisition Thesis (Year 3–4)

Polis is shaped like npm before GitHub acquired it:
- OSS-first registry / hub
- Becomes infrastructure the ecosystem routes through
- Strategic acquirer with adjacent product surface

Target acquirers: GitHub/Microsoft, Hugging Face, AWS/Bedrock
Target exit: $50M–$300M (npm path) or $200M–$1B+ (open core path)

---

## Notes for AI Assistants

- Always use Apache 2.0 license headers in new files
- Python code follows PEP 8
- TypeScript follows strict mode
- No blockchain required — did:web is pure W3C, no crypto layer
- Sandbox security is critical — never skip rate limits or network sealing
- Keep the 90-second demo in mind — every feature should make it better
- This is a student FYP — code must be explainable and defensible in a thesis
