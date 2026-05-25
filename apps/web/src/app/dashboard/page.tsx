// Copyright 2026 Shmeezki — Apache 2.0
import { auth, currentUser } from "@clerk/nextjs/server";
import { redirect } from "next/navigation";

export default async function DashboardPage() {
  const { userId } = await auth();
  if (!userId) redirect("/");

  const user = await currentUser();
  const githubUsername =
    user?.externalAccounts?.find((a) => a.provider === "github")?.username ??
    user?.username ??
    "unknown";

  const did = `did:web:polis.dev:users:${githubUsername}`;

  return (
    <main className="max-w-4xl mx-auto px-6 py-16">
      <h1 className="text-3xl font-bold mb-1">Dashboard</h1>
      <p className="text-zinc-500 mb-8">Welcome back, {githubUsername}</p>

      <div className="border border-zinc-200 dark:border-zinc-800 rounded-lg p-6 mb-6">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-400 mb-3">
          Your Identity
        </h2>
        <div className="font-mono text-sm break-all bg-zinc-50 dark:bg-zinc-900 rounded p-3">
          {did}
        </div>
        <p className="text-xs text-zinc-400 mt-2">
          DID document:{" "}
          <a
            href={`https://polis.dev/users/${githubUsername}/did.json`}
            className="underline"
            target="_blank"
            rel="noreferrer"
          >
            polis.dev/users/{githubUsername}/did.json
          </a>
        </p>
      </div>

      <div className="border border-dashed border-zinc-300 dark:border-zinc-700 rounded-lg p-12 text-center text-zinc-400">
        Agent repos — Sprint 3
      </div>
    </main>
  );
}
