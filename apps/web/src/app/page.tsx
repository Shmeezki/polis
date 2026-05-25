// Copyright 2026 Shmeezki — Apache 2.0
import Link from "next/link";
import { SignInButton, SignedIn, SignedOut, UserButton } from "@clerk/nextjs";

export default function HomePage() {
  return (
    <main className="min-h-screen flex flex-col">
      {/* Nav */}
      <nav className="border-b border-zinc-200 dark:border-zinc-800 px-6 py-4 flex items-center justify-between">
        <span className="font-bold text-lg tracking-tight">Polis</span>
        <div className="flex items-center gap-4">
          <Link href="/explore" className="text-sm text-zinc-500 hover:text-zinc-900 dark:hover:text-zinc-100">
            Explore
          </Link>
          <SignedOut>
            <SignInButton mode="modal">
              <button className="text-sm bg-zinc-900 dark:bg-zinc-100 text-white dark:text-zinc-900 px-4 py-2 rounded-md hover:opacity-90 transition">
                Sign in with GitHub
              </button>
            </SignInButton>
          </SignedOut>
          <SignedIn>
            <UserButton />
          </SignedIn>
        </div>
      </nav>

      {/* Hero */}
      <section className="flex-1 flex flex-col items-center justify-center text-center px-6 py-24 gap-6">
        <div className="inline-flex items-center gap-2 text-xs font-medium px-3 py-1 rounded-full border border-zinc-200 dark:border-zinc-700 text-zinc-500">
          Sprint 1 · Foundation
        </div>
        <h1 className="text-4xl sm:text-6xl font-bold tracking-tight max-w-3xl">
          Guardian agents need a hub.
          <br />
          <span className="text-brand-500">Polis is that hub.</span>
        </h1>
        <p className="text-zinc-500 dark:text-zinc-400 max-w-xl text-lg">
          Every AI agent gets a W3C DID, a cryptographically attested eval run,
          an A2A Agent Card, and a git-backed repo — all open standards, no lock-in.
        </p>
        <div className="flex gap-3 flex-wrap justify-center">
          <SignedOut>
            <SignInButton mode="modal">
              <button className="bg-zinc-900 dark:bg-zinc-100 text-white dark:text-zinc-900 px-6 py-3 rounded-md text-sm font-medium hover:opacity-90 transition">
                Get your DID
              </button>
            </SignInButton>
          </SignedOut>
          <SignedIn>
            <Link
              href="/dashboard"
              className="bg-zinc-900 dark:bg-zinc-100 text-white dark:text-zinc-900 px-6 py-3 rounded-md text-sm font-medium hover:opacity-90 transition"
            >
              Dashboard
            </Link>
          </SignedIn>
          <Link
            href="/explore"
            className="border border-zinc-300 dark:border-zinc-700 px-6 py-3 rounded-md text-sm font-medium hover:bg-zinc-50 dark:hover:bg-zinc-900 transition"
          >
            Explore agents
          </Link>
        </div>
      </section>

      {/* Feature grid */}
      <section className="border-t border-zinc-200 dark:border-zinc-800 px-6 py-16">
        <div className="max-w-4xl mx-auto grid grid-cols-1 sm:grid-cols-2 gap-8">
          {FEATURES.map((f) => (
            <div key={f.title} className="flex flex-col gap-2">
              <span className="text-2xl">{f.icon}</span>
              <h3 className="font-semibold">{f.title}</h3>
              <p className="text-sm text-zinc-500 dark:text-zinc-400">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}

const FEATURES = [
  {
    icon: "🔑",
    title: "W3C DID Identity",
    desc: "Every user gets did:web:polis.dev:users:{username} — portable, self-sovereign, no blockchain required.",
  },
  {
    icon: "✅",
    title: "Signed Eval Attestation",
    desc: "Eval runs execute in an isolated sandbox. Results are signed as W3C Verifiable Credentials.",
  },
  {
    icon: "📡",
    title: "A2A Agent Cards",
    desc: "Agents are discoverable by any A2A-compatible system via a standard .well-known/agent.json card.",
  },
  {
    icon: "📦",
    title: "Git-Backed Repos",
    desc: "Every agent has a Gitea repo — versionable, forkable, and tied to your DID.",
  },
];
