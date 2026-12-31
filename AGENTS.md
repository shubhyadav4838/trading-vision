# Trading Vision — Engineering & Agent Rulebook

Authoritative repository governance for **Trading Vision** (Strategy-Learning VLM Trading Workbench). Every human and AI agent working in this repository MUST read `AGENTS.md` and `docs/execution_status.md` before planning, researching, or modifying code.

## 1. Authority & Rule Precedence

- **Multica Runtime Priority:** Auto-managed `.agents/rules/multica-runtime-*.md` files and per-agent `Agent Identity` (e.g., strictly read-only Researcher vs. Coder) override workflow steps in this file. Read-only agents must NEVER edit repository files or run Git mutations.
- **Repository Path Authority:** The monorepo layout in Section 3 (`backend/slices/*`, `backend/core/`, `frontend/`, `training/`, `docs/`) overrides generic folder examples (such as top-level `slices/`, `core/`, or `playbooks/`) in generic agent profiles.
- **Progress SSOT:** `docs/execution_status.md` is the single source of truth for all 120 sub-phases (`1.1`–`12.10`).

## 2. Single-Sub-Phase Execution Lock

- Execute **EXACTLY ONE** approved sub-phase (`Trading Vision Phase X.Y`) per ticket and commit.
- Always read `AGENTS.md` and `docs/execution_status.md` first.
- **NEVER** implement future sub-phases, pre-install future dependencies, create unapproved configs, or refactor unrelated slices.
- Stay strictly inside the active sub-phase's file allowlist; log out-of-scope observations as notes rather than making drive-by edits.
- Keep this file concise (`<= 180` lines) to protect agent rule budgets.

## 3. Monorepo Topology & Vertical-Slicing Import Law

```text
Trading-vision/
├── .agents/          # Reserved for project skills/subagents (never edit Multica runtime files)
├── backend/
│   ├── core/         # Shared settings, DB/R2/Qdrant clients, deterministic helpers, shared DTOs
│   ├── slices/       # 7 isolated vertical slices (ZERO cross-slice imports)
│   │   ├── alerts_ledger/
│   │   ├── charting_api/
│   │   ├── market_data/
│   │   ├── notion_etl/
│   │   ├── prefilter/
│   │   ├── self_learning/
│   │   └── vlm_agent/
│   └── tests/        # Unit, integration, and import-boundary architecture tests
├── docs/             # Architecture specs & execution_status.md
├── frontend/         # Next.js App Router + KLineChart workbench
└── training/         # Cloud Colab/Kaggle QLoRA fine-tuning scripts & configs
```

**Hard Vertical-Slicing Import Law:**
- Any slice `backend/slices/<slice_a>/*` **MAY** import from `backend/core/*`.
- Any slice `backend/slices/<slice_a>/*` **MUST NEVER** import from any sibling `backend/slices/<slice_b>/*`.
- `backend/core/*` **MUST NEVER** import from `backend/slices/*`.
- Cross-slice coordination happens only through FastAPI routers, Neon PostgreSQL tables, shared DTOs/contracts in `backend/core/`, or explicit top-level application wiring.
- Ephemeral outputs (rendered charts, exports, CSV/Parquet dumps, scratch runs) go strictly in gitignored paths (`runs/`, `data/`, `datasets/`, `artifacts/`, `exports/`, `tmp/`).

## 4. Backend Python Standards (Strict `uv`-Only Law)

- Stack inside `backend/`: **Python 3.12+** + **FastAPI**, locked with `pyproject.toml` and `uv.lock`.
- **Strict `uv`-Only Rule:** Always use `uv init`, `uv sync`, `uv add`, and `uv run <cmd>` (`uv run pytest`, `uv run ruff`, `uv run uvicorn`) inside `backend/`.
- **EXPLICITLY BANNED:** Never invoke global Anaconda `python`, `pip`, `pip install`, `conda install`, or `py -m pip` — never pollute `C:\Users\shubh\anaconda3`.
- Never commit `.venv/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, or `.mypy_cache/`.

## 5. Frontend Standards

- Stack inside `frontend/`: **Next.js (App Router)**, **TypeScript (`strict: true`)**, **TailwindCSS**, **Zustand**, and **KLineChart (Apache 2.0)**.
- Runtime: **Node 22+** / `npm`. Do not introduce proprietary charting widgets or licensed TradingView dependencies.
- Never commit `node_modules/`, `.next/`, `out/`, `.turbo/`, or `*.tsbuildinfo`.

## 6. Windows 11 / PowerShell 5.1 & Multica `in_place` Hygiene

This workspace runs on Windows 11 with **Windows PowerShell 5.1** (`pwsh` 7+ is not installed) in Multica `in_place` mode at `"C:\vs code\Trading-vision"`.

- **No POSIX Chaining:** Never use `&&` or `||` in PowerShell 5.1 commands; separate statements with `;` and explicitly verify `$LASTEXITCODE` or `$?`.
- **UTF-8 (No BOM) + LF (`\n`) Only:** `.gitattributes` enforces `* text=auto eol=lf`. Write all text, code, JSON, YAML, and Markdown files as UTF-8 without BOM and LF line endings. **NEVER** write repository files with PowerShell `>`, `>>`, `Out-File`, or `Set-Content -Encoding UTF8` (they emit UTF-16LE or UTF-8 BOM + CRLF). Use editor write tools or `[System.IO.File]::WriteAllText($p, $s, [System.Text.UTF8Encoding]::new($false))`.
- **Quote Space-Containing Paths:** Always quote `"C:\vs code\Trading-vision"` and use `-LiteralPath` in PowerShell cmdlets (`Set-Location`, `Test-Path`, `Get-ChildItem`, `Remove-Item`).
- **Multica `in_place` Protection (CRITICAL):**
  - **NEVER** run `git clean` (with any flags) — it deletes live Multica runtime files mid-run.
  - **NEVER** edit, stage, move, or delete `.multica/`, `.agents/rules/multica-runtime-*.md`, or `.agents/skills/multica-platform/` (all gitignored).
  - Transient Windows CLI comment files (e.g., `./reply.md`) must NEVER be staged and must be deleted immediately after the CLI command succeeds.

## 7. 8GB RAM Cloud-First Law

Local hardware has **7.71 GB physical RAM** (~8GB class). Keep local processes strictly lean:

- **FORBIDDEN LOCALLY:** Docker Desktop, local PostgreSQL, local Qdrant, local Redis/Kafka, and local PyTorch or VLM weight loading (`*.safetensors`, `*.pt`, `*.pth`, `*.ckpt`, `*.gguf`, `*.bin`).
- **Approved Cloud Infrastructure:**
  - **Neon PostgreSQL** — trade journal, OHLCV candles, audits, risk state, paper ledger.
  - **Cloudflare R2** — permanent trade screenshots, rendered chart snapshots, dataset shards.
  - **Qdrant Cloud** — multimodal RAG and process-memory vector index.
  - **Google Colab / Kaggle GPUs** — Qwen3-VL-8B QLoRA fine-tuning and heavy GPU benchmarks.

## 8. Trading Safety Law

- **Default Mode:** Strictly **`ALERT_ONLY` / Paper Ledger**.
- **Zero Live Exchange Keys:** Never place live order-execution API keys in code, commits, or `.env` until explicitly unlocked by the founder after Phase 10–11 safety validation and shadow-mode sign-off.
- **Public/Read-Only Feeds & Secrets:** Early market-data integrations use public or read-only feeds only. Secrets live strictly in gitignored `.env` (documented with empty placeholders in `.env.example`).
- **Non-AI Deterministic Risk Guardrails:** Deterministic code guardrails (max daily drawdown, exposure caps, position sizing, kill-switch, circuit breakers) ALWAYS override all VLM/LLM outputs. Models can never bypass, weaken, or disable risk checks.

## 9. Git, Naming & Status Update Workflow

- **Naming Standard:** Never put internal board or workspace ticket prefixes in commits, code, docs, or headings — always use `Trading Vision Phase X.Y`.
- **Explicit Staging Only:** Stage ONLY allowlisted paths (`git add <path1> <path2>`). Never run blind `git add .` or `git add -A`.
- **Atomic Commit per Sub-Phase:** Format `<type>(phase-X.Y): <concise summary>` (e.g., `docs(phase-1.2): add AGENTS.md rulebook and execution status tracker`).
- **Per-Phase Branching & Push Policy:** Create one branch per major phase (`phase-1`, `phase-2`, ..., `phase-12`) from `main`. Every sub-phase (`X.Y`) commits atomically to `phase-X` and pushes to `origin/phase-X` with `GIT_TERMINAL_PROMPT=0` after all Exit Gate checks pass. Merge `phase-X` into `main` only after sub-phase `X.10` passes its final phase Exit Gate. Never commit sub-phase work directly to `main` and never force-push.
- **Status Tracker Update Rule:** Update **ONLY** the active sub-phase row in `docs/execution_status.md` (`Status = DONE`, `Commit = pending-sha` because a commit cannot embed its own hash, plus brief `Notes`). As the sole permitted historical metadata edit, the immediately following sub-phase may backfill the prior `DONE` row's 7-char SHA from `git log`.
- **Mandatory Exit Gate:** Never move an issue to `In Review` until every Exit Gate command passes and its verbatim output is posted.

## 10. Quick Pre-Flight & Exit Checklist

| Gate | Requirement |
| :--- | :--- |
| **Start** | Read `AGENTS.md` + `docs/execution_status.md`; confirm single active sub-phase allowlist. |
| **Code** | Zero cross-slice imports; `uv` only in `backend/`; TS strict + KLineChart in `frontend/`; zero local DB/Docker/LLM. |
| **Safety** | Default `ALERT_ONLY` / Paper Ledger; zero live trading keys; deterministic risk override intact. |
| **Files** | UTF-8 (no BOM), LF (`\n`) endings; quoted paths + `-LiteralPath`; Multica runtime dirs untouched; zero `git clean`. |
| **Commit** | Explicit `git add`, atomic `<type>(phase-X.Y): ...`, only active row updated in `docs/execution_status.md`. |
| **Verify** | Run full Exit Gate, confirm clean `git status --short --untracked-files=all`, push to `origin/phase-X`, report outputs. |
