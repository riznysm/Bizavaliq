# Developer setup and testing

For ordinary use, follow the [local installation guide](local-installation.md). This page is for developers who want to run the individual services without Docker or reproduce automated checks.

## Run from source

Prerequisites are Python 3.14, Node.js 24, PostgreSQL 17 or later, and the `psql` client. Commands below run from the repository root unless stated otherwise.

| Step | Windows PowerShell | macOS/Linux |
|---|---|---|
| Copy settings | `Copy-Item .env.example .env` | `cp .env.example .env` |
| Create a venv | `python -m venv .venv` | `python3 -m venv .venv` |
| Activate | `.\.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Install Python dependencies | `python -m pip install -r requirements.runtime.txt` | Same |
| Install frontend dependencies | `npm.cmd --prefix frontend ci` | `npm --prefix frontend ci` |

If PowerShell blocks activation, run Python commands with `.\.venv\Scripts\python.exe` directly. Use `psql -h 127.0.0.1 -U postgres -d postgres -W` to connect as a local administrative user (substitute your administrator role if needed). Run these once:

```sql
CREATE DATABASE bizavaliq;
CREATE ROLE bizavaliq_app LOGIN;
\password bizavaliq_app
```

The last line is a `psql` command that prompts for the application password. Put that password in `DB_PASSWORD` in `.env`. Leave the other local database settings unchanged unless you changed the database name or port. Run the migration with the owner connection, using the password prompt through `psql` for role creation and a private libpq password file for the migration. Set up [PostgreSQL's password file](https://www.postgresql.org/docs/current/libpq-pgpass.html) for the owner entry, or use a private client session with a temporary `PGPASSWORD` environment variable.

| Step | Windows PowerShell | macOS/Linux |
|---|---|---|
| Configure migration owner | `$env:BIZAVALIQ_MIGRATION_URL = 'postgresql://postgres@127.0.0.1/bizavaliq'` | `export BIZAVALIQ_MIGRATION_URL=postgresql://postgres@127.0.0.1/bizavaliq` |
| Apply migrations | `python -m backend.setup_database` | Same |
| Generate legacy sample forecast fixtures | `python -m backend.ml.prepare_sales_data` | Same |
| Run API | `python -m uvicorn backend.rag_api:app --reload` | Same |
| Run Vite in another terminal | `npm.cmd --prefix frontend run dev -- --host 127.0.0.1` | `npm --prefix frontend run dev -- --host 127.0.0.1` |

Open <http://127.0.0.1:5173>. Vite proxies `/api` to FastAPI on port 8000. If you want the single-process local build, run the frontend `build` script, set `BIZAVALIQ_FRONTEND_DIR` to the absolute path of `frontend/dist`, and start FastAPI using the same module. Open port 8000 for that build.

## Checks

Use an isolated `bizavaliq_test_db` and set `DB_NAME` to that exact name before running the backend suite. Create it as the database owner, reuse the restricted test role within the isolated PostgreSQL instance, and migrate it with an owner URL that points to the test database.

```text
python -m unittest backend.test_api backend.test_assistant_service backend.test_business_analysis backend.test_deployment backend.test_rag backend.test_release backend.test_sample_assistant backend.test_security backend.test_sessions
```

From the frontend folder, use `npm.cmd run lint` and `npm.cmd run build` on Windows. On macOS and Linux substitute `npm`. Against a disposable local app at port 8000, install Chromium with `npx.cmd playwright install chromium` and run `npx.cmd playwright test` on Windows. Use `npx` on macOS and Linux. The browser tests create synthetic accounts and records.

### Troubleshooting

| Symptom | Check |
|---|---|
| Readiness returns 503 | Verify credentials, connectivity, the target database, and migration output. |
| Import or sign-in returns 403 | Use the documented URL, or list the exact frontend origin in `BIZAVALIQ_TRUSTED_ORIGINS`. |
| Forecast requires more data | Use complete, consecutive months and the first day of each month. Product summary uploads have no time series. |
| The hosted sign-in cookie is missing | Use HTTPS and the final canonical origin. |
| Compose fails on an initialized volume after a password edit | The initial credentials are already stored in PostgreSQL. Change the role password and synchronize the environment setting. |

See [architecture](architecture.md), [security](security.md) and [deployment](deployment.md) for implementation details.
