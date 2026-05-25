# Polis

**Guardian agents need a hub. Polis is that hub.**

Polis is an open, protocol-native trust infrastructure for AI agents. Every agent gets a W3C DID, a reproducible sandboxed evaluation with cryptographic attestation, an A2A Agent Card, and a git-backed repo.

---

## What Every Agent Gets

| Primitive | Standard |
|---|---|
| Portable identity | W3C DID Core v1.0 (`did:web`) |
| Signed eval attestation | W3C VC Data Model v2.0 |
| Agent discoverability | A2A Agent Card |
| Versioned code | Gitea-backed git repo |

---

## Tech Stack

| Layer | Choice |
|---|---|
| Frontend | Next.js 15 + TypeScript + Tailwind + shadcn/ui |
| Backend | FastAPI + GraphQL (Strawberry) |
| Auth | Clerk + GitHub OAuth |
| DID | did:web (default), did:key (ephemeral) |
| VC Issuance | W3C VC Data Model v2.0 |
| Database | PostgreSQL 16 |
| Git Storage | Gitea (self-hosted) |
| Object Storage | Cloudflare R2 |
| Vector DB | Qdrant |
| Sandbox | Firecracker microVMs (Docker fallback) |
| Eval Orchestration | inspect_ai + promptfoo |
| MCP Runtime | Anthropic MCP SDK (Python) |
| A2A Runtime | Google A2A SDK (Python) |
| Observability | OpenTelemetry + Grafana Cloud |
| Deployment | Docker Compose → k3s |

---

## Repo Structure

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
├── prototype/        # Throwaway prototype
├── context.md        # AI context file
├── README.md
└── LICENSE
```

---

## The 90-Second Demo

1. Sign in → receive DID: `did:web:polis.dev:users:student-a`
2. Show agent repo with `agent.yaml`, eval suite, signed W3C VC
3. Switch to second user — their agent needs research
4. Trigger cross-user A2A invocation — signed handshake
5. Show execution traces for both agents

> *Two agents. Two users. Two frameworks. Zero trust assumptions. All open standards.*

---

## Team

| Name | Role |
|---|---|
| Zaki | Lead / Frontend / Product |
| Shehryar | Backend / Identity Lead |
| Sameer | DevSecOps / Sandbox Lead |

Organization: [Shmeezki](https://github.com/shmeezki)

---

## License

Apache 2.0 — see [LICENSE](LICENSE)
