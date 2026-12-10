# Architecture and data model

The development server (Vite) proxies browser calls to FastAPI. The release image builds the frontend once and serves it with the API on a single origin. `backend/rag_api.py` assembles the complete API. `backend/api.py` contains the shared FastAPI application and its core routes. Run the full entry point for deployment and demos.

## Persistent tables

| Table | Purpose | Key constraints |
|---|---|---|
| `public.app_users` | Login records | Unique normalized email, identity primary key, Argon2id password hash |
| `public.user_sessions` | Revocable sessions | Unique SHA-256 token digest, expiry, user foreign key, expiry index |
| `public.datasets` | Named imports | Owner FK and owner-first index, required owner for new writes |
| `public.product_summaries` | Product-level revenue and expenses | Dataset FK, unique product name per dataset, bounded two-decimal values |
| `bizavaliq_migrations.applied` | Schema migration ledger | Migration filename is the primary key |

A dataset insert and all product inserts commit in the same transaction. Reads join through the dataset owner or filter directly by owner. Old rows with a null owner remain inaccessible to normal accounts. Preserve them during migration and assign an owner only after verifying provenance.

The signup and sign-in paths are in `auth_api.py`, `account_repository.py`, and `session_repository.py`. Uploads use `upload_api.py` and `data_loader.py`, then write through `repository.py`. `analytics.py` computes revenue, cost, profit, and margin from the stored decimal values. A zero revenue has no defined profit margin.

## Monthly analysis and knowledge

The separate monthly analysis channel aggregates dated CSV rows by month, keeps chronology during validation, compares linear regression with a baseline, and uses the lower-validation-error method for projection. Linear features represent trend and seasonality. MAE is the average absolute validation error in LKR. RMSE gives more weight to large misses. The model can be worse than recent averages, and its historical errors cannot measure unknown future accuracy.

Isolation Forest scores monthly behavior. Rule-based comparisons supply business context, including the metrics that changed and the direction of change. A flag identifies a period worth reviewing. Recommendations summarize observed issues and give the user an investigation to perform.

`assistant_service.py` and `local_knowledge.py` support on-device retrieval. TF-IDF puts more weight on discriminating terms and cosine similarity ranks the short passages in the built-in library. A distinct rule-based endpoint answers preset questions about synthetic business data. Both are available with cloud features disabled.

Gemini and pgvector remain API-only experiments. The optional knowledge path requires a server feature flag, a valid key, and per-request consent. Vector retrieval uses its own flag and database. The browser sends general local knowledge questions only and keeps imported datasets out of both AI experiments.
