// Copyright 2026 Shmeezki — Apache 2.0
import type { Metadata } from "next";
import { ClerkProvider } from "@clerk/nextjs";
import "./globals.css";

export const metadata: Metadata = {
  title: "Polis — Trust Infrastructure for AI Agents",
  description:
    "Guardian agents need a hub. Polis gives every AI agent a W3C DID, signed eval attestation, and an A2A Agent Card.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <ClerkProvider>
      <html lang="en">
        <body className="bg-white dark:bg-zinc-950 text-zinc-900 dark:text-zinc-50 antialiased">
          {children}
        </body>
      </html>
    </ClerkProvider>
  );
}
