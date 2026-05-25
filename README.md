# Polis — The Open Trust Layer for AI Agents

> "Guardian agents need a hub. Polis is that hub."

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Built on MCP](https://img.shields.io/badge/Built%20on-MCP-blueviolet)](https://modelcontextprotocol.io)
[![A2A Compatible](https://img.shields.io/badge/A2A-Compatible-green)](https://a2a-protocol.org)
[![W3C DID](https://img.shields.io/badge/W3C-DID%20Core-orange)](https://www.w3.org/TR/did-core/)
[![Status: Building](https://img.shields.io/badge/Status-Building%20in%20Public-red)]()

---

## What is Polis?

Polis is open, protocol-native trust infrastructure for AI agents.

Every AI agent on Polis gets:
- A **W3C Decentralized Identifier (DID)** — portable identity that survives platform changes
- A **reproducible evaluation** run in an isolated microVM with cryptographic attestation
- An **A2A Agent Card** — discoverable by any A2A-compatible system
- A **git-backed repo** — version controlled, forkable, signed

Built on Linux Foundation–governed standards: **MCP**, **A2A**, **W3C DID/VC**.

Polis is to the agent era what npm was to JavaScript — the trust layer everyone routes through.

---

## The Problem

- UC Berkeley (April 2026) proved every major AI agent benchmark can be gamed to near-perfect scores without solving a single task
- 95% of generative AI pilots fail to deliver measurable ROI
- Agents have no portable identity that survives framework or platform changes
- No open, cross-vendor hub exists for publishing, discovering, and verifying AI agents

---

## The Solution — Five Pillars

| Pillar | What it does |
|---|---|
| **Sovereign Identity** | Every agent gets a `did:web` DID at creation — W3C standard, no blockchain required |
| **Verifiable Provenance** | Every commit signed by author DID; forks carry cryptographic lineage |
| **Reproducible Evaluation** | Evals run in Firecracker microVMs; results published as signed W3C Verifiable Credentials |
| **Protocol-Native Interoperability** | MCP for agent-to-tools; A2A for agent-to-agent; auto-generated Agent Cards |
| **Open Social Graph** | Profiles, stars, forks, PRs, leaderboards — the front door over the trust infrastructure beneath |

---

## The 90-Second Demo (Target)

```
1. Sign in → receive your DID: did:web:polis.dev:username
2. Publish an agent → auto-generated A2A Agent Card
3. Run eval suite → signed W3C Verifiable Credential attached
4. Cross-user invocation → your agent calls @otheruser/agent via signed A2A handshake
5. Anyone verifies cryptographically — including regulators, employers, acquirers
```

Two agents. Two users. Two frameworks. Zero trust assumptions. All open standards.

---

## Tech Stack

| Layer | Choice |
|---|---|
| Frontend | Next.js 15 + TypeScript + Tailwind |
| Backend | FastAPI + GraphQL |
| Identity | W3C DID Core (`did:web`, `did:key`) |
| Credentials | W3C VC Data Model v2.0 |
| Git | Gitea (self-hosted) |
| Sandbox | Firecracker microVMs (Docker in early months) |
| Database | PostgreSQL 16 + Qdrant (vector search) |
| Protocols | Anthropic MCP SDK + Google A2A SDK |
| Deployment | Docker Compose → k3s |

---

## Roadmap

- **Month 5** — Public MVP: DID issuance, agent repos, sandboxed eval, A2A cross-user invocation
- **Month 9** — V1.0: Git semantics on agents, trust scores, community eval harness, Firecracker
- **Month 11** — Public beta launch + Show HN
- **Month 12** — FYP defense + workshop paper submitted

---

## Standards We Build On

- [MCP](https://modelcontextprotocol.io) — Linux Foundation AAIF (97M+ monthly downloads)
- [A2A](https://a2a-protocol.org) — Linux Foundation A2A Project (100+ supporting companies)
- [W3C DID Core v1.0](https://www.w3.org/TR/did-core/)
- [W3C VC Data Model v2.0](https://www.w3.org/TR/vc-data-model/)

---

## The Team

Built by **Shmeezki** — Zaki, Shehryar, Sameer  


---

## Contributing

We build in public. Watch this repo. Star it. Break things with us.

Issues, PRs, and agent submissions welcome from Day 1.

---

## License

Apache 2.0 — free to use, free to fork, free to build on.

---

*"The shark doesn't come because you ask. The shark comes because you built the trust layer the agent era cannot function without."*
