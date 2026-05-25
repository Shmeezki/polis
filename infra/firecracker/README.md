# Firecracker Sandbox — Sprint 11+

Eval runs in V1.0 will execute inside Firecracker microVMs for stronger isolation.

## Why Firecracker

- Sub-125ms boot time
- Hardware-level isolation (KVM)
- No network by default — eval code cannot exfiltrate data
- Used in production by AWS Lambda

## Setup (Linux only)

```bash
# Install Firecracker
curl -L -o /usr/local/bin/firecracker \
  https://github.com/firecracker-microvm/firecracker/releases/latest/download/firecracker-v1.9.0-x86_64
chmod +x /usr/local/bin/firecracker

# Build a minimal rootfs (Ubuntu 22.04 base + Python 3.12)
# See scripts/build-rootfs.sh (Sprint 11)
```

## Config

See `vm-config.json` for the base microVM configuration.

Key security decisions:
- `network-interfaces: []` — no network inside the VM
- `mem_size_mib: 512` — capped memory
- `vcpu_count: 1` — single CPU for reproducible evals
- Read-only rootfs option for forensic integrity (Sprint 11)

## Docker Fallback (Sprints 4–10)

Until Firecracker is wired up, the eval runner uses Docker with:
```
--network none --memory 512m --cpus 1 --read-only
```
