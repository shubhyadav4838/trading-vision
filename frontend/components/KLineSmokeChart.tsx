"use client";

import type { Chart, KLineData, Period } from "klinecharts";
import { useEffect, useRef } from "react";
import { type Timeframe, useAppStore } from "@/stores/appStore";

const TIMEFRAMES: Timeframe[] = ["15m", "1h", "4h", "1d"];

const PERIOD_MAP: Record<Timeframe, Period> = {
  "15m": { span: 15, type: "minute" },
  "1h": { span: 1, type: "hour" },
  "4h": { span: 4, type: "hour" },
  "1d": { span: 1, type: "day" },
};

const BASE_TS = Date.UTC(2026, 0, 1, 0, 0, 0);
const HOUR_MS = 3_600_000;

const RAW_OHLCV: ReadonlyArray<
  readonly [number, number, number, number, number]
> = [
  [94120, 94480, 93950, 94310, 182.4],
  [94310, 94690, 94200, 94550, 214.1],
  [94550, 94740, 94180, 94260, 165.8],
  [94260, 94420, 93810, 93990, 240.3],
  [93990, 94360, 93880, 94290, 198.7],
  [94290, 94820, 94210, 94710, 312.5],
  [94710, 95040, 94580, 94920, 287.2],
  [94920, 95180, 94760, 94840, 229.6],
  [94840, 95090, 94410, 94530, 203.4],
  [94530, 94780, 94320, 94670, 174.9],
  [94670, 95220, 94610, 95140, 341.0],
  [95140, 95560, 95020, 95480, 389.5],
  [95480, 95710, 95290, 95350, 264.8],
  [95350, 95590, 94980, 95110, 251.3],
  [95110, 95380, 94890, 95260, 192.6],
  [95260, 95640, 95180, 95520, 276.4],
  [95520, 95890, 95440, 95790, 318.2],
  [95790, 96020, 95610, 95880, 295.1],
  [95880, 96150, 95520, 95640, 334.7],
  [95640, 95910, 95410, 95760, 211.9],
  [95760, 96240, 95700, 96120, 356.8],
  [96120, 96480, 95980, 96360, 402.5],
  [96360, 96550, 96090, 96210, 268.3],
  [96210, 96680, 96140, 96540, 329.4],
];

const SMOKE_CANDLES: KLineData[] = RAW_OHLCV.map(
  ([open, high, low, close, volume], index) => ({
    timestamp: BASE_TS + index * HOUR_MS,
    open,
    high,
    low,
    close,
    volume,
  }),
);

export function KLineSmokeChart() {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const chartRef = useRef<Chart | null>(null);
  const symbol = useAppStore((state) => state.symbol);
  const timeframe = useAppStore((state) => state.timeframe);
  const setTimeframe = useAppStore((state) => state.setTimeframe);
  const initialSymbolRef = useRef(symbol);
  const initialTimeframeRef = useRef(timeframe);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) {
      return;
    }

    let active = true;
    let disposeFn: ((dcs: HTMLElement | Chart | string) => void) | null = null;
    let observer: ResizeObserver | null = null;

    void (async () => {
      const klinecharts = await import("klinecharts");
      if (!active || !containerRef.current) {
        return;
      }

      const chart = klinecharts.init(container, { styles: "dark" });
      if (!chart) {
        return;
      }

      disposeFn = klinecharts.dispose;
      chartRef.current = chart;

      chart.setSymbol({
        ticker: initialSymbolRef.current,
        pricePrecision: 2,
        volumePrecision: 2,
      });
      chart.setPeriod(PERIOD_MAP[initialTimeframeRef.current]);
      chart.setDataLoader({
        getBars: ({ type, callback }) => {
          callback(type === "init" ? SMOKE_CANDLES : [], false);
        },
        subscribeBar: () => {},
        unsubscribeBar: () => {},
      });

      observer = new ResizeObserver(() => {
        chartRef.current?.resize();
      });
      observer.observe(container);
    })();

    return () => {
      active = false;
      observer?.disconnect();
      if (disposeFn) {
        disposeFn(container);
      }
      chartRef.current = null;
    };
  }, []);

  useEffect(() => {
    const chart = chartRef.current;
    if (!chart) {
      return;
    }
    chart.setSymbol({
      ticker: symbol,
      pricePrecision: 2,
      volumePrecision: 2,
    });
    chart.setPeriod(PERIOD_MAP[timeframe]);
  }, [symbol, timeframe]);

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-3">
          <span className="font-mono text-sm font-semibold text-zinc-100">
            {symbol}
          </span>
          <div className="flex items-center gap-1 rounded-md border border-zinc-800 bg-zinc-950 p-0.5">
            {TIMEFRAMES.map((tf) => {
              const selected = tf === timeframe;
              return (
                <button
                  key={tf}
                  type="button"
                  onClick={() => setTimeframe(tf)}
                  className={`rounded px-2.5 py-1 font-mono text-xs transition-colors ${
                    selected
                      ? "bg-zinc-700 text-zinc-100"
                      : "text-zinc-400 hover:bg-zinc-800 hover:text-zinc-200"
                  }`}
                >
                  {tf}
                </button>
              );
            })}
          </div>
        </div>
        <span className="text-xs text-zinc-400">
          KLineCharts v10 (Apache-2.0) &middot; 24 static smoke candles
        </span>
      </div>
      <div
        ref={containerRef}
        className="h-[460px] w-full overflow-hidden rounded-md border border-zinc-800 bg-zinc-950"
      />
    </div>
  );
}
