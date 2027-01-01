# Trading Vision — Execution Status Tracker (12 Phases / 120 Sub-Phases)

Single source of truth for **Trading Vision** execution progress across **Stages I–IV** (`1.1` through `12.10`).

- **Status Legend:** `DONE` (verified & committed) | `IN_PROGRESS` (active approved sub-phase) | `BLOCKED` (missing prerequisite/decision) | `PENDING` (locked until prior gates clear)
- **Update Rule:** Each completed sub-phase updates **ONLY** its own active row (`Status = DONE`, `Commit = pending-sha`). The immediately following sub-phase may backfill the 7-char Git SHA from `git log --grep="phase-X.Y" -1 --format=%h` into the prior `DONE` row's `Commit` cell.
- **Current Progress:** `5 / 120` sub-phases complete (`1.1`–`1.5`) | **Next Locked Sub-Phase:** `Trading Vision Phase 1.6`

---

## Stage I — Foundation, Trade ETL & Market Data Spine (Phases 1–3)

### Phase 1: Foundation, Cloud Free-Tier Provisioning & Scaffolding (`1.1`–`1.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1.1 | Monorepo Skeleton & Git Initialization | Root layout, `.gitignore`, `.gitattributes`, `README.md`, `origin/main` | DONE | `75461cb` | 16 tracked files verified on `origin/main` |
| 1.2 | `AGENTS.md` Rulebook & Execution Status Tracker | Root `AGENTS.md` governance rulebook & 120-row `docs/execution_status.md` | DONE | `0a2eccf` | Backfill SHA in Phase 1.3; `docs/.gitkeep` cleaned |
| 1.3 | Backend `uv` + Python 3.12 + FastAPI Bootstrap | `backend/pyproject.toml`, `uv.lock`, FastAPI app shell & `/health` | DONE | `b5c49e0` | uv-managed Python 3.12, FastAPI `/health`, pytest + ruff passing; `backend/tests/.gitkeep` cleaned |
| 1.4 | Frontend Next.js + Tailwind + Zustand + KLineChart Bootstrap | `frontend/package.json`, App Router (TS strict), KLineChart base mount | DONE | `60c5a43` | Next.js 16 + Tailwind v4 + Zustand v5 + KLineCharts v10 (Apache 2.0) shell, /api & /health proxy rewrites, tsc + build passing; `frontend/.gitkeep` cleaned |
| 1.5 | Env Contracts & Cloud Free-Tier Provisioning Spec | `.env.example`, `backend/core/config.py` (Pydantic Settings), setup guide | DONE | `pending-sha` | Typed pydantic-settings contract, ALERT_ONLY & live-key guards, .env.example, cloud provisioning guide; `backend/core/.gitkeep` cleaned |
| 1.6 | Neon PostgreSQL Async Pool & Alembic Migrations | `backend/core/db.py` (async SQLAlchemy), Alembic config & base schema | PENDING | — | Zero local Postgres; SSL enforced |
| 1.7 | Cloudflare R2 Object Storage Client | `backend/core/storage.py` (S3-compatible upload, presigned URLs, SHA-256) | PENDING | — | Permanent screenshot archival layer |
| 1.8 | Qdrant Cloud Vector Client & Collection Schemas | `backend/core/vector.py`, multimodal & text collection definitions | PENDING | — | Cloud-only vector store |
| 1.9 | Shared Core Schemas, Boundary Linter & Quality Checks | `backend/core/schemas.py`, `frontend/types/trading.ts`, `backend/tests/test_architecture.py`, Ruff, Pytest, TSC | PENDING | — | Canonical DTOs + automated vertical-slicing guard |
| 1.10 | Stage I Foundation Smoke Test & System Status View | Backend `/health/deps` (Neon/R2/Qdrant) + Frontend system status banner | PENDING | — | Phase 1 exit gate |

### Phase 2: Notion Trade ETL & Expiring Screenshot Archival Engine (`2.1`–`2.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2.1 | Notion API Client & Schema Discovery Probe | `backend/slices/notion_etl/`: read-only DB schema inspector & rate limiter | PENDING | — | Respects Notion 3 req/s rate limit |
| 2.2 | Trade Journal Database Schema & Migration | Neon tables `trades`, `trade_screenshots`, `etl_sync_runs` (Alembic) | PENDING | — | Idempotent `notion_page_id` upsert key |
| 2.3 | Expiring S3 URL Extractor & Block Walker | Recursive Notion block/property scanner capturing expiring S3 image URLs | PENDING | — | Captures pre-expiry (<1 hr TTL) |
| 2.4 | R2 Archival Worker & SHA-256 Deduplication | Stream Notion images -> SHA-256 hash -> Cloudflare R2 immutable keys | PENDING | — | Eliminates expiring Notion URL rot |
| 2.5 | Deterministic Trade Metadata Normalizer | Symbol, side, timeframe, entry/SL/TP, R-multiple, session & tag parsing | PENDING | — | Strict Pydantic validation |
| 2.6 | Incremental Sync Cursor & Idempotent Upsert Engine | `last_edited_time` checkpoints, retry backoff & dead-letter error log | PENDING | — | Safe repeated sync runs |
| 2.7 | Image Integrity, EXIF Strip & Dimension Metadata | Validate PNG/JPEG/WebP integrity; store width/height/aspect ratio in Neon | PENDING | — | Prepares clean VLM image metadata |
| 2.8 | Notion ETL FastAPI Endpoints & Manual Sync Trigger | `POST /api/notion-etl/sync`, `GET /api/notion-etl/status`, `GET /api/trades` | PENDING | — | Wired via isolated slice router |
| 2.9 | Historical Trade Backfill Dry-Run & Reconciliation Report | Reconcile Notion row count vs Neon & R2 archived assets; flag missing media | PENDING | — | Data completeness audit |
| 2.10 | Notion ETL Automated Tests & Phase 2 Exit Gate | Mocked Notion/R2 unit & integration tests; boundary linter pass | PENDING | — | Phase 2 exit gate |

### Phase 3: Multi-Year Market Data Backfill & Live Exchange WebSocket Spine (`3.1`–`3.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 3.1 | OHLCV Time-Series Schema & Indexing Strategy | Neon `candles` table (symbol, exchange, timeframe, UTC open_time) + indexes | PENDING | — | Tuned for multi-year range scans |
| 3.2 | Exchange Adapter Interface & Read-Only REST Client | `backend/slices/market_data/`: public REST OHLCV adapter | PENDING | — | Public market feeds only (no trade keys) |
| 3.3 | Multi-Year Historical Backfill CLI & Rate-Limit Pacer | Paginated multi-year 1m/5m/15m/1h/4h/1d backfill with resume cursor | PENDING | — | Chunked batch inserts into Neon |
| 3.4 | Candle Gap Detector, Continuity Validator & Repair Job | Detect missing bars, duplicates, OHLC anomalies & auto-heal gaps | PENDING | — | Time-series continuity guarantee |
| 3.5 | Higher-Timeframe Deterministic Resampler | Aggregate 1m/5m candles into 15m/1h/4h/1d aligned to UTC boundaries | PENDING | — | Strict zero-lookahead resampling |
| 3.6 | Live Exchange WebSocket Ingestor & Auto-Reconnect | Async WS client with heartbeat, backoff & confirmed bar-close detector | PENDING | — | Lean memory footprint (<8GB host) |
| 3.7 | Live Tick/Candle Fan-Out & Internal Event Bus | `backend/core/` in-process pub-sub / SSE / WS broadcaster | PENDING | — | Zero local Redis/Kafka needed |
| 3.8 | Market Data Query & Live Stream Endpoints | `GET /api/market-data/candles`, `WS /ws/market-data/{symbol}/{tf}` | PENDING | — | Time-range & cursor pagination |
| 3.9 | Trade-to-Market Context Snapshot Joiner | Join historical Notion trades to exact pre/post OHLCV candle windows | PENDING | — | Enables replay & VLM dataset joins |
| 3.10 | Market Data Tests, Continuity Check & Phase 3 Exit Gate | Gap-repair tests, WS reconnect tests & Neon query latency check | PENDING | — | Phase 3 exit gate |

---

## Stage II — Open-Source Charting Workbench, Replay & Audit Memory (Phases 4–6)

### Phase 4: TradingView-Style Open-Source Workbench Core — KLineChart UI (`4.1`–`4.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 4.1 | Charting API Slice & Candle Payload Formatter | `backend/slices/charting_api/`: KLineChart OHLCV + symbol metadata API | PENDING | — | Clean backend-frontend contract |
| 4.2 | Dark-Mode Workbench Shell & Responsive Layout | `frontend/`: top bar, left drawing rail, right inspector, bottom panel | PENDING | — | TailwindCSS dark workbench theme |
| 4.3 | KLineChart Core Wrapper & High-FPS Controls | Zoom, pan, crosshair, OHLC legend, UTC/local timezone toggle, hotkeys | PENDING | — | Apache 2.0 KLineChart wrapper |
| 4.4 | Symbol Search, Watchlist & Multi-Timeframe Switcher | Fast symbol/TF switching with Zustand state & URL query persistence | PENDING | — | Lazy history load on scroll-left |
| 4.5 | Live WebSocket Candle Streaming Integration | Connect KLineChart to `/ws/market-data` with live ticks & health badge | PENDING | — | Graceful reconnect UX |
| 4.6 | Built-In Technical Indicators & Sub-Pane Manager | EMA/SMA, Volume, RSI, MACD, ATR overlays & saved indicator templates | PENDING | — | Pure client-side calculation |
| 4.7 | Multi-Chart Synchronized Layout (1x1, 2x1, 2x2) | Synced crosshair & symbol binding across HTF/LTF chart panes | PENDING | — | Supports top-down MTF analysis |
| 4.8 | Historical Trade Overlay Markers & R2 Screenshot Drawer | Plot archived Notion entry/SL/TP markers + side-by-side R2 image viewer | PENDING | — | Bridges journal & live charts |
| 4.9 | Workspace Layout Persistence (Local + Neon Profiles) | Save/load chart layouts, indicator presets & watchlists in Neon | PENDING | — | Zero layout loss across sessions |
| 4.10 | Workbench UI Verification & Phase 4 Exit Gate | TypeScript strict build, component tests & live WS smoke check | PENDING | — | Phase 4 exit gate |

### Phase 5: Interactive Drawing Engine, Historical Replay & VLM BBox Export (`5.1`–`5.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 5.1 | Drawing Primitive Schema & Neon Persistence | Neon `chart_drawings` table (trendline, ray, fib, zone, RR tool) | PENDING | — | Normalized time+price coordinates |
| 5.2 | Core KLineChart Custom Drawing Tools | Trendline, horizontal S/R, supply/demand box, channel, text note | PENDING | — | Magnet snap-to-OHLC mode |
| 5.3 | Risk-Reward Position Tool & Setup Zone Annotations | Visual Long/Short Entry-SL-TP overlay with live R:R & structure tags | PENDING | — | Strategy-native annotation tool |
| 5.4 | Drawing CRUD API & Layer Management Panel | Save/edit/delete/hide/lock drawings per symbol & TF via `charting_api` | PENDING | — | Undo/redo history in Zustand |
| 5.5 | Bar-by-Bar Historical Replay Engine (Backend + UI) | Cut chart at arbitrary past timestamp; step +1 bar or play at 1x–10x | PENDING | — | Strict future-candle masking |
| 5.6 | Multi-Timeframe Synchronized Replay Clock | Align HTF & LTF panes strictly to replay timestamp with zero peek | PENDING | — | Leak-free replay training |
| 5.7 | Paper Replay Trade Execution & Outcome Logger | Place simulated replay trades; record outcomes into Paper Ledger | PENDING | — | Feeds deliberate practice corpus |
| 5.8 | Pixel-Coordinate BBox Projection Engine | Convert time/price drawings to normalized `[x1, y1, x2, y2]` canvas BBoxes | PENDING | — | Exact visual alignment with PNGs |
| 5.9 | Chart Snapshot + VLM Ground-Truth Annotation Exporter | Export clean chart PNG + structured BBox/label JSON to R2 & Neon | PENDING | — | Feeds Phase 8–9 VLM corpus |
| 5.10 | Drawing, Replay & BBox Export Tests + Phase 5 Exit Gate | BBox projection accuracy tests, replay leak checks & UI build verify | PENDING | — | Phase 5 exit gate |

### Phase 6: Process-First 4-Quadrant Audit System & Multimodal RAG Memory (`6.1`–`6.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 6.1 | 4-Quadrant Process-First Rubric & Schema | Neon `trade_audits`: Good/Bad Process x Win/Loss classification schema | PENDING | — | Decouples process quality from luck |
| 6.2 | Playbook Rule Registry & Structured Checklist Model | Versioned strategy playbook rules (triggers, invalidations, filters) in Neon | PENDING | — | Structured rule SSOT |
| 6.3 | Post-Trade Audit Scoring Engine | `backend/slices/self_learning/`: compute process score & rule violations | PENDING | — | Deterministic scoring logic |
| 6.4 | Interactive Trade Audit Review UI & Scorecard | Audit drawer pairing chart snapshot, playbook ticks, notes & quadrant badge | PENDING | — | Fast daily post-trade review |
| 6.5 | Multimodal Embedding Pipeline (Cloud API) | Generate text + chart-image embeddings via cloud API (zero local PyTorch) | PENDING | — | Respects 8GB RAM cloud-first law |
| 6.6 | Qdrant Cloud Indexing & Payload Metadata | Index audited trades, mistakes & golden setups with regime/quadrant filters | PENDING | — | Fast filtered ANN search |
| 6.7 | Hybrid Similarity Retrieval Engine (Visual + Regime) | Retrieve top-K analogous historical setups + cautionary bad-process examples | PENDING | — | Few-shot memory for Stage B VLM |
| 6.8 | 4-Quadrant Analytics & Mistake Pattern Dashboard | Equity vs process-score charts, rule-violation frequency & quadrant matrix | PENDING | — | Surfaces hidden bad-process wins |
| 6.9 | Curated Golden & Anti-Pattern Example Pinning | Pin verified benchmark trades into high-priority Qdrant memory sets | PENDING | — | Human-curated memory quality |
| 6.10 | Audit System & RAG Retrieval Tests + Phase 6 Exit Gate | End-to-end audit -> embed -> Qdrant retrieval integration tests | PENDING | — | Phase 6 exit gate |

---

## Stage III — Pre-Filter, VLM Evaluation & QLoRA Fine-Tuning (Phases 7–9)

### Phase 7: Multi-Timeframe Hierarchy, Regime Matrix & Stage A Pre-Filter (`7.1`–`7.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 7.1 | Multi-Timeframe Alignment Context Builder | `backend/slices/prefilter/`: assemble HTF bias (1D/4H) + 1H + trigger LTF | PENDING | — | Deterministic top-down context |
| 7.2 | Market Regime Classifier (Trend / Range / Volatility) | ADX/EMA slope, ATR percentile, compression & session liquidity classifier | PENDING | — | Fast deterministic compute |
| 7.3 | Market Structure & Key Level Detector | Swing highs/lows, BOS/CHoCH candidates, PDH/PDL & session extremes | PENDING | — | Explainable numeric structure |
| 7.4 | Liquidity Sweep & Impulse Zone Screener | Detect sweeps, reclaim bars, FVG zones & key-level proximity candidates | PENDING | — | High-recall setup screening |
| 7.5 | Regime-to-Strategy Compatibility Matrix | Map active regime + session against playbook allow/deny rules before VLM | PENDING | — | Cuts >80% noisy VLM evaluations |
| 7.6 | Stage A Candidate Scoring & Deduplication Gate | Cooldown windows, per-symbol throttles & candidate queue in Neon | PENDING | — | Prevents duplicate alert storms |
| 7.7 | Watchlist Scanner Scheduler & Candle-Close Hook | Auto-run Stage A on confirmed candle closes from `market_data` | PENDING | — | Event-driven zero-poll design |
| 7.8 | Stage A Pre-Filter Inspector UI & Rejection Logs | Frontend panel showing regime matrix, passed candidates & veto reasons | PENDING | — | Full filter observability |
| 7.9 | Historical Stage A Recall & Noise-Reduction Backtest | Replay 12+ months OHLCV to verify historical Notion trade recall vs pass rate | PENDING | — | Quantitative threshold calibration |
| 7.10 | Pre-Filter Unit Tests & Phase 7 Exit Gate | Deterministic indicator/regime fixtures & zero-lookahead proof | PENDING | — | Phase 7 exit gate |

### Phase 8: Headless Chart Renderer & Stage B VLM Setup Evaluator MVP (`8.1`–`8.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 8.1 | Headless Chart Rendering Spec & Visual Standard | `backend/slices/vlm_agent/`: canonical dark candle/EMA/level render spec | PENDING | — | Identical visuals for train & infer |
| 8.2 | Multi-Timeframe Composite Chart Renderer | Lightweight headless renderer (mplfinance/Pillow) generating HTF+LTF PNGs | PENDING | — | <500ms render; lean local RAM |
| 8.3 | Render Caching & R2 Audit Artifact Archival | Persist every evaluated chart composite to R2 with hash & Neon link | PENDING | — | Immutable visual audit trail |
| 8.4 | Strict JSON VLM Output Schema & Pydantic Parser | Verdict (`TAKE`/`WATCH`/`SKIP`), confidence, levels, invalidation, rule checks | PENDING | — | Zero brittle prose parsing |
| 8.5 | Cloud VLM Provider Abstraction Layer | Pluggable cloud VLM client (OpenAI-compatible / OpenRouter / Colab) | PENDING | — | Zero local model weight loading |
| 8.6 | RAG-Augmented Prompt Builder (Playbook + Memory) | Inject playbook rules, Stage A regime context & top-K Qdrant analogs | PENDING | — | Strategy-conditioned reasoning |
| 8.7 | Stage B Evaluator Orchestration Pipeline | Stage A candidate -> render PNG -> fetch RAG -> cloud VLM -> validate/save | PENDING | — | Strict latency & token budget caps |
| 8.8 | Setup Evaluation Inspector UI (Visual + Reasoning Card) | Render composite PNG, retrieved analogs, checklist & structured VLM verdict | PENDING | — | Human-auditable AI output |
| 8.9 | Offline Evaluation Benchmark Harness (Golden Set) | Score Stage B MVP precision, recall, JSON validity & latency on archived trades | PENDING | — | Pre-QLoRA baseline benchmark |
| 8.10 | Stage B VLM Tests & Phase 8 Exit Gate | Mocked VLM contract tests, schema fallback tests & baseline report | PENDING | — | Phase 8 exit gate |

### Phase 9: Cloud QLoRA Fine-Tuning Pipeline — Qwen3-VL-8B on Colab/Kaggle (`9.1`–`9.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 9.1 | VLM Multimodal Dataset Builder & Quality Gate | `training/`: convert audited Neon trades + R2 snapshots + BBoxes to JSONL | PENDING | — | Strict schema & image validation |
| 9.2 | Temporal Leak-Free Split & Class-Balance Sampler | Time-ordered train/val/test split; balance verdicts & 4-quadrant examples | PENDING | — | Zero future leakage |
| 9.3 | Dataset Manifest Versioning & R2 Artifact Sync | Upload versioned dataset manifests & image shards to Cloudflare R2 | PENDING | — | Reproducible training lineage |
| 9.4 | Colab/Kaggle 4-Bit QLoRA Config (Qwen3-VL-8B) | Unsloth/PEFT/TRL hyperparams tuned for T4/L4/P100 VRAM caps | PENDING | — | 100% cloud GPU execution |
| 9.5 | Reproducible Cloud Training Notebook & Runner Script | One-click Colab/Kaggle runner pulling R2 dataset & saving LoRA checkpoints | PENDING | — | Resumable across session limits |
| 9.6 | Training Telemetry, Loss Curves & Eval Checkpointing | Log train/val loss, JSON schema validity & BBox IoU per epoch to Neon/R2 | PENDING | — | Overfit detection & early stopping |
| 9.7 | Adapter Registry & Model Metadata Catalog | Neon `model_adapters` table linking dataset version, scores & R2 adapter URI | PENDING | — | Traceable adapter governance |
| 9.8 | Head-to-Head Eval: Base Cloud VLM vs QLoRA Adapter | Run Phase 8 benchmark comparing base VLM vs fine-tuned Qwen3-VL-8B LoRA | PENDING | — | Quantified uplift sign-off |
| 9.9 | Cloud Inference Serving Bridge (OpenAI-Compatible API) | Serve QLoRA adapter over HTTPS endpoint (Modal/vLLM/Colab) for `vlm_agent` | PENDING | — | Seamless Stage B model swap |
| 9.10 | Training Reproducibility Audit & Phase 9 Exit Gate | Dry-run dataset build, config checks & benchmark uplift verification | PENDING | — | Phase 9 exit gate |

---

## Stage IV — Risk Guardrails, Self-Learning & Production Launch (Phases 10–12)

### Phase 10: Hard Risk Guardrails, Real-Time Alerts & HITL Dispatch (`10.1`–`10.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 10.1 | Deterministic Risk Policy Schema & Config Store | `backend/slices/alerts_ledger/`: daily drawdown, exposure, leverage & symbol caps | PENDING | — | Non-AI risk policy SSOT |
| 10.2 | Hard Risk Guardrail Engine (VLM Override Authority) | Pre-dispatch deterministic validator vetoing any setup breaching risk limits | PENDING | — | Always overrides VLM outputs |
| 10.3 | Kill-Switch, Circuit Breaker & Cooldown State Machine | Instant global halt toggle + automatic loss/drawdown circuit breaker in Neon | PENDING | — | Fail-closed safety default |
| 10.4 | Position Sizing & R-Multiple Calculator | Deterministic equity-based sizing from entry, SL distance, fees & slippage | PENDING | — | Pure code math (zero LLM math) |
| 10.5 | Paper Ledger Execution & Virtual Fill Engine | Track paper entries, partial TPs, stops & PnL against live candle stream | PENDING | — | Default `ALERT_ONLY` / Paper mode |
| 10.6 | Real-Time Alert Formatter & Multi-Channel Dispatcher | Dispatch chart snapshot + setup card + risk badge to Telegram/Discord/Webhook | PENDING | — | Idempotent delivery with retries |
| 10.7 | Human-in-the-Loop (HITL) Approval Workflow | One-click Approve / Reject / Modify (with reason tags) in UI or bot | PENDING | — | Mandatory human dispatch gate |
| 10.8 | Live Alert Feed, Paper Positions & Risk Gauge UI | Frontend live queue, kill-switch control & daily drawdown meter | PENDING | — | Real-time risk visibility |
| 10.9 | Adversarial Risk Guardrail Fuzz & Fail-Closed Tests | Prove bad VLM JSON, NaN prices, stale feeds & limit breaches fail-closed | PENDING | — | Safety-critical verification |
| 10.10 | Risk, Alert & Paper Ledger Exit Gate | End-to-end Stage A -> Stage B -> Risk Gate -> Alert -> HITL Paper Fill test | PENDING | — | Phase 10 exit gate |

### Phase 11: Conversational Override Bar, Dual-Speed Self-Learning & Shadow Mode (`11.1`–`11.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 11.1 | Conversational Override Bar UI & Command Parser | `frontend/` + `self_learning`: natural-language tactical trader override bar | PENDING | — | Trader retains strategic control |
| 11.2 | Ephemeral Policy Override Rules (Time-Bounded) | Convert overrides into structured expiring constraints read by Stage A/B | PENDING | — | Never weakens hard risk guardrails |
| 11.3 | Fast-Loop Self-Learning: Instant RAG Memory Updates | Immediately embed HITL rejections, overrides & audits into Qdrant Cloud | PENDING | — | Adapts in seconds without retrain |
| 11.4 | Slow-Loop Self-Learning: DPO/ORPO Dataset Delta Queue | Accumulate verified HITL override pairs & 4-quadrant outcomes for DPO/QLoRA cycle | PENDING | — | Scheduled weight refinement feed |
| 11.5 | Drift Detection & Confidence Calibration Monitor | Track VLM confidence vs empirical win-rate/process-score & regime drift | PENDING | — | Early warning for edge decay |
| 11.6 | Shadow Mode Parallel Evaluation Engine | Run candidate adapters/prompts silently on live bars with zero user alerts | PENDING | — | Zero-risk A/B validation |
| 11.7 | Shadow-vs-Champion Comparison Dashboard | Compare paper expectancy, process score, veto rate & calibration in UI | PENDING | — | Evidence-based promotion |
| 11.8 | Champion Promotion & One-Click Adapter Rollback | Versioned cutover to winning adapter/prompt with instant regression rollback | PENDING | — | Auditable model releases |
| 11.9 | 30-Day Shadow / Paper Validation Dossier Generator | Export risk, drawdown, process-score & HITL agreement report for founder review | PENDING | — | Pre-live safety sign-off gate |
| 11.10 | Self-Learning & Shadow Mode Tests + Phase 11 Exit Gate | Override expiry, fast-loop RAG & shadow-isolation automated test suite | PENDING | — | Phase 11 exit gate |

### Phase 12: Production Hardening, Multi-Tenant LoRA Swapping & B2B Launch (`12.1`–`12.10`)

| ID | Sub-Phase | Target Scope | Status | Commit | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 12.1 | Multi-Tenant Auth, RBAC & Tenant Isolation Schema | `tenant_id` scoping + PostgreSQL Row-Level Security (RLS) across Neon | PENDING | — | Strict tenant data boundaries |
| 12.2 | Per-Tenant R2 Prefixes & Qdrant Partitioning | Namespace R2 object keys & Qdrant tenant filters with isolation tests | PENDING | — | Zero cross-tenant memory leakage |
| 12.3 | Dynamic Multi-Tenant LoRA Adapter Router | Route each tenant's Stage B inference to its dedicated LoRA on shared GPU serve | PENDING | — | Scalable B2B personalization |
| 12.4 | API Rate Limiting, Quota Metering & Billing Hooks | Per-tenant VLM evaluation quotas, usage ledger & billing webhook integration | PENDING | — | Protects cloud unit economics |
| 12.5 | Security Hardening, Secret Rotation & Audit Logging | OWASP API review, encrypted secret handling, immutable audit logs & CORS | PENDING | — | Production security baseline |
| 12.6 | Observability: Structured Logs, Metrics & Alerting | Latency histograms, WS uptime, VLM error rates & cloud quota alerts | PENDING | — | Fast incident detection |
| 12.7 | Automated Backups, Disaster Recovery & Restore Drills | Neon branch/snapshot backup test, R2 lifecycle rules & recovery runbook | PENDING | — | Verified disaster recovery |
| 12.8 | CI/CD Pipeline & Staging Environment Deployment | GitHub Actions lint/test/build + automated staging deploy | PENDING | — | Repeatable zero-downtime deploys |
| 12.9 | Onboarding Flow, Starter Playbooks & Operator Docs | Guided Notion import wizard, starter playbooks & B2B operator guide | PENDING | — | Smooth first-user activation |
| 12.10 | Production Go-Live Readiness Audit & Launch Sign-Off | Load test, tenant-isolation audit, safety checklist & founder launch sign-off | PENDING | — | Final Trading Vision release gate |
