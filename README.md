# Bizavaliq

Bizavaliq is a business intelligence workspace for turning retail sales records into financial reports. Import product summaries to compare revenue, costs, and margins. Supply a separate monthly history to forecast revenue, investigate unusual changes, and review suggested actions. The project is an educational portfolio application. Financial estimates and guidance require human review.

## What you can do

- Create an account, sign in, and keep a private library of CSV and Excel datasets.
- Find profitable and loss-making products, sort and filter the product table, export CSV, and print to PDF.
- Forecast from synthetic sample data or 24–120 consecutive months of your own history. Compare chronological validation error with a baseline and investigate periods flagged by Isolation Forest.
- Ask preset questions about the sample business or use the local TF-IDF knowledge assistant for general guidance. These workflows run without an external AI account, model download, or API key.

![Product summary dashboard using synthetic retail data](docs/screenshots/business-overview.png)

[Dark-mode revenue forecast](docs/screenshots/revenue-forecast-dark.png) · [Mobile sign-in](docs/screenshots/mobile-sign-in.png)

## Download and run on your computer

Docker Desktop is the simplest way to run Bizavaliq on Windows or macOS. On Linux, use Docker Engine with the Compose v2 plugin. The source download contains the project and its instructions.

1. Open the repository on GitHub, choose the green **Code** button, then **Download ZIP**. If you are reviewing the draft release, select the `codex/bizavaliq-release` branch first. Extract the ZIP and open a terminal in the folder that contains `compose.yaml`. If you use Git instead, run `git clone https://github.com/riznysm/Bizavaliq.git` and `cd Bizavaliq`.
2. Start Docker. In Windows PowerShell, run these commands from the extracted folder. On macOS or Linux, run `cp .env.example .env` and open `.env` in a text editor instead.

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```

3. Set `POSTGRES_PASSWORD` and `DB_PASSWORD` to two different random local passwords. Random alphanumeric values work without extra quoting. Save the file as `.env` and keep those passwords private.
4. Build the app image and start the database, migration job, and web app.

   ```text
   docker compose build migrate
   docker compose up -d
   docker compose logs migrate
   ```

5. Open <http://127.0.0.1:8000>. Choose **Create an account**, then sign in with your new account. Go to **Datasets**, choose **Use sample CSV**, then **Import dataset** to see your first report. Use **Download sample CSV** to save a copy.

Use `docker compose down` to stop the app. The database stays in a named volume, so the same account and datasets are available the next time you run `docker compose up -d`. Each local installation has its own database. A hosted account and a local account are separate.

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

## Try the application

1. Register and then sign in. Open **Datasets** and select **Use sample CSV**, or download [the bundled sample CSV](frontend/public/sample-sales.csv).
2. Enter a dataset name, select the file and choose **Import dataset**. Imported product summaries require the `name,revenue,expenses` columns, accept CSV and XLSX, and are stored per account in PostgreSQL.
3. Review the KPIs and use the product table filters. Choose **Download CSV** or **Print / Save PDF**.
4. Choose **Try sample data** under the history analysis section. To analyse your own history, upload a separate CSV with `date,name,revenue,expenses` and dates such as `2024-01-01`. Its results are returned to the browser and the raw file is not persisted by the application.
5. Try a business knowledge question, then sign out using the account menu.

## Engineering

| Layer | Implementation |
|---|---|
| Browser | React, TypeScript, Vite, and local IBM Plex Sans fonts |
| API | FastAPI and Uvicorn |
| Persistence | PostgreSQL with Psycopg, versioned SQL, and separate owner and runtime roles |
| Analysis | Decimal arithmetic for saved reports, Pandas and NumPy, scikit-learn forecasting and isolation forest |
| Delivery | Single non-root Docker image, Docker Compose, GitHub Actions, optional Render and Neon |

```mermaid
flowchart LR
  U["Browser workspace"] --> A["FastAPI"]
  A --> P["PostgreSQL"]
  A --> M["Local analysis"]
  A --> K["Local knowledge"]
```

- [Architecture, schema and model methodology](docs/architecture.md)
- [Security and privacy review](docs/security.md)
- [Deployment and environment reference](docs/deployment.md)
- [Design research and interface changes](docs/design.md)
- [Release findings and verification](docs/PROGRESS.md)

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

## Hosted demo status

There is no public demo URL. Render required payment information to create the Free web service in this workspace, so deployment stopped before the app went live. The local Docker setup above runs the full application independently of Render or Neon.

The hosting configuration is in [render.yaml](render.yaml), and the [deployment guide](docs/deployment.md) covers service limits and the checks required before adding a live URL.

## Limitations and next steps

The assistant searches a curated knowledge library, and sample questions refer to synthetic data. Model error depends on the input time series and cannot guarantee future performance. Public registration lacks email verification, MFA, and account recovery. The hosted demo configuration limits registrations and imports. Self-service account and dataset deletion are future work. Use synthetic data for public demonstrations.

## Author

**Mohamed Rizny** · B.Sc. (Hons.) in Management & Information Technology, University of Kelaniya, Sri Lanka.

[GitHub](https://github.com/riznysm) · [Portfolio](https://riznysm.me)

IBM Plex Sans and the linked dependencies are distributed under their own licenses. No project license has been selected by the author.
