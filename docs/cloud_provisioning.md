# Cloud Free-Tier Provisioning Guide

Trading Vision follows the **8GB RAM Cloud-First Law**: zero local Docker, PostgreSQL, Qdrant, or Redis. Provision each free-tier service incrementally as its phase begins.

## 1. Local `.env` Setup & Safety

Copy the committed template to a gitignored local `.env`:

```powershell
Set-Location -LiteralPath "C:\vs code\Trading-vision"
Copy-Item -LiteralPath ".env.example" -Destination ".env"
git check-ignore -v .env
```

- **Never** commit `.env` or paste real secrets into code, docs, or issues.
- Keep `EXECUTION_MODE=ALERT_ONLY` (default). Only `ALERT_ONLY` and `PAPER` are accepted.
- **Never** add live exchange order-execution keys (e.g., `BINANCE_API_KEY`, `BYBIT_API_SECRET`, `EXCHANGE_API_KEY`, `LIVE_EXECUTION_ENABLED`); `backend/core/config.py` fails closed if any are populated.
- Blank placeholders (`KEY=`) in `.env` are ignored safely, so you only need to fill keys for phases you have started.

---

## 2. Neon PostgreSQL (Phase 1.6)

- **Free Tier Limits:** 1 GB storage/project, 100 CU-hours/month (up to 2 CU), scale-to-zero after 5 min idle, 10 branches, 5 GB egress. No credit card required.
- **Setup Steps:**
  1. Sign up at Neon and create a new project (PostgreSQL 16+ in the region closest to you).
  2. In **Connection Details**, copy the connection string for the default database (`neondb`).
  3. **Pooled vs. Direct:** Use the **pooled** host (`-pooler`) for runtime FastAPI traffic and the **direct** host for Alembic schema migrations when needed.
  4. Prefix the scheme with `postgresql+asyncpg://` and keep SSL enforced (`sslmode=require`).
  5. Note for Phase 1.6 `asyncpg`: if Neon includes `&channel_binding=require` in the copied URI, keep it intact in `.env`—Phase 1.6 `backend/core/db.py` will handle `asyncpg` query-param compatibility (`ssl=require` vs libpq params).
- **`.env` Key:**
  - `DATABASE_URL=postgresql+asyncpg://<user>:<pass>@<ep-host>.neon.tech/neondb?sslmode=require`

---

## 3. Cloudflare R2 Object Storage (Phase 1.7)

- **Free Tier Limits:** 10 GB-month **Standard** storage, 1M Class A ops/month, 10M Class B ops/month, **$0 egress**.
- **Billing & Storage Class Warning:**
  - Cloudflare requires a **payment method on file** to activate R2. Usage stays **$0** within the free tier when using **Standard** storage only.
  - **Do NOT select Infrequent Access**—it bills from byte 1 and is not covered by the free tier.
- **Setup Steps:**
  1. Open Cloudflare Dashboard -> **R2 Object Storage** and copy your Account ID (`R2_ACCOUNT_ID`).
  2. Create a **private** bucket using the **Standard** storage class (e.g., `trading-vision-media`).
  3. Go to **Manage R2 API Tokens** -> **Create API token**:
     - Permissions: **Object Read & Write** (least privilege).
     - Scope: **Apply to specific buckets only** -> select your bucket.
  4. Copy the Access Key ID and Secret Access Key shown once at creation.
  5. Build the exact S3 endpoint URL: `https://<R2_ACCOUNT_ID>.r2.cloudflarestorage.com`.
- **`.env` Keys:**
  - `R2_ACCOUNT_ID`
  - `R2_ACCESS_KEY_ID`
  - `R2_SECRET_ACCESS_KEY`
  - `R2_BUCKET_NAME`
  - `R2_ENDPOINT_URL`

---

## 4. Qdrant Cloud Vector Index (Phase 1.8)

- **Free Tier Limits:** 1 GB RAM, 4 GB disk, 0.5 vCPU single-node forever-free cluster. (Cloud signup may prompt card verification depending on account/region.)
- **Inactivity Warning:** Free clusters are **suspended after 1 week** of inactivity and **deleted after 4 weeks** of inactivity. Keep active or snapshot before long pauses.
- **Setup Steps:**
  1. Sign in to Qdrant Cloud and create a **Free** tier cluster.
  2. Copy the cluster HTTPS endpoint including port `:6333`.
  3. Under **API Keys**, create a **cluster-scoped** API key for your new cluster.
- **`.env` Keys:**
  - `QDRANT_URL=https://<cluster>.aws.cloud.qdrant.io:6333`
  - `QDRANT_API_KEY`

---

## 5. Notion Internal Integration (Phase 2.1)

- **Free Tier Limits:** Free on all Notion plans. Expect ~**3 req/s** API rate limit.
- **Why R2 Archival Exists:** Notion file/image S3 URLs expire in **~1 hour**. Phase 2 ETL downloads them pre-expiry and archives them permanently in Cloudflare R2.
- **Setup Steps:**
  1. Open Notion **Settings & Members -> Connections -> Develop or manage integrations** (or `notion.so/profile/integrations`).
  2. Create a new **Internal Integration** in your workspace with **Read content** capability only (no update/insert needed for read-only ETL).
  3. Copy the Internal Integration Secret (`ntn_...` or `secret_...`).
  4. **Mandatory Sharing Step:** Open your Trading Journal database in Notion -> click `...` (top right) -> **Connections** -> **Connect to** -> select your integration. Without this step, the API returns `404 object_not_found`.
  5. Extract the 32-character hex `NOTION_DATABASE_ID` from the database URL: `https://www.notion.so/<workspace>/<DATABASE_ID>?v=<view_id>`.
- **`.env` Keys:**
  - `NOTION_API_KEY`
  - `NOTION_DATABASE_ID`

---

## 6. Telegram Alert Bot (Optional — Phase 10.6)

Only needed when enabling alert dispatch in Phase 10.6:
1. Message `@BotFather` on Telegram and run `/newbot` to receive `TELEGRAM_BOT_TOKEN`.
2. Send a message to your bot, then read `result[0].message.chat.id` from `https://api.telegram.org/bot<TOKEN>/getUpdates` to set `TELEGRAM_CHAT_ID`.
3. Keep both empty in `.env` until Phase 10.6.
