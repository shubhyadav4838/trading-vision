import { create } from "zustand";

export type Timeframe = "15m" | "1h" | "4h" | "1d";

export interface AppState {
  symbol: string;
  timeframe: Timeframe;
  executionMode: "ALERT_ONLY";
  setSymbol: (symbol: string) => void;
  setTimeframe: (timeframe: Timeframe) => void;
}

export const useAppStore = create<AppState>()((set) => ({
  symbol: "BTCUSDT",
  timeframe: "1h",
  executionMode: "ALERT_ONLY",
  setSymbol: (symbol) => set({ symbol }),
  setTimeframe: (timeframe) => set({ timeframe }),
}));
