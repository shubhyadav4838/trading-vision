import { KLineSmokeChart } from "@/components/KLineSmokeChart";

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-6xl flex-col gap-4 p-4 sm:p-6">
      <header className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-zinc-800 bg-zinc-900/70 px-4 py-3">
        <div className="flex items-baseline gap-3">
          <h1 className="text-lg font-semibold tracking-tight text-zinc-100">
            Trading Vision
          </h1>
          <span className="text-xs font-medium text-zinc-400">
            Phase 1.4 Shell
          </span>
        </div>
        <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-300">
          ALERT_ONLY / Paper Ledger
        </span>
      </header>
      <section className="rounded-lg border border-zinc-800 bg-zinc-900/50 p-4">
        <KLineSmokeChart />
      </section>
    </main>
  );
}
