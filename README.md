# Trading Vision

Strategy-Learning VLM Trading Workbench.

## Locked Tech Stack (8GB RAM Cloud-First Discipline)

Zero local Docker, database, or LLM inference services are run on the local 8GB RAM Windows machine.

- **Backend:** Python 3.12 + FastAPI (Vertical Slicing) managed via `uv` (`pyproject.toml` + `uv.lock`)
- **Frontend:** Next.js (TypeScript) + TailwindCSS + Zustand + KLineChart (Apache 2.0)
- **Cloud Infrastructure:** Neon PostgreSQL, Cloudflare R2, Qdrant Cloud, Colab/Kaggle QLoRA (Qwen3-VL-8B)

## Monorepo Structure

```text
Trading-vision/
├── .agents/                  # Reserved for specialist subagents & skills
├── backend/
│   ├── core/                 # Shared deterministic helpers & cross-cutting primitives
│   ├── slices/               # 7 isolated vertical slices (zero cross-slice imports)
│   │   ├── alerts_ledger/
│   │   ├── charting_api/
│   │   ├── market_data/
│   │   ├── notion_etl/
│   │   ├── prefilter/
│   │   ├── self_learning/
│   │   └── vlm_agent/
│   └── tests/                # Backend test suite
├── docs/                     # Architecture & project documentation
├── frontend/                 # Next.js + KLineChart workbench
└── training/                 # Colab/Kaggle QLoRA training scripts & configs
```

## Roadmap / Phase Status

- **Phase 1.1:** Monorepo skeleton & Git initialization *(current)*
- **Phase 1.2:** `AGENTS.md` agentic architecture rules
- **Phase 1.3:** Backend `uv` + FastAPI bootstrap
- **Phase 1.4:** Frontend Next.js + KLineChart bootstrap

## Local Prerequisites

- Git (`core.longpaths=true`; LF line endings enforced via `.gitattributes` for Windows-to-Linux/Colab compatibility)
- `uv` + Python 3.12+
- Node 22+ / npm
- **Windows note:** Always quote workspace paths containing spaces (e.g., `"C:\vs code\Trading-vision"`) and use `-LiteralPath` in PowerShell scripts.
