# Bizavaliq

**AI-powered business intelligence for retail sales and financial analysis.**

Bizavaliq helps you turn CSV or Excel business records into clear financial reports. Explore revenue, expenses and profit, compare products, forecast future revenue, identify unusual changes and get business guidance from a local knowledge assistant.

Built as a full-stack educational portfolio project by Mohamed Rizny, a Management & Information Technology undergraduate at the University of Kelaniya, Sri Lanka.

**[Download Bizavaliq (ZIP)](https://github.com/riznysm/Bizavaliq/archive/refs/heads/main.zip)** · **[Step-by-step installation](docs/local-installation.md)** · **[Technical documentation](#documentation)**

[![Bizavaliq CI](https://github.com/riznysm/Bizavaliq/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/riznysm/Bizavaliq/actions/workflows/ci.yml)

No external AI account, API key or cloud database is needed for the standard local application. There is no hosted public demo at present.

![Bizavaliq financial dashboard with synthetic retail data](docs/screenshots/business-overview.png)

[Revenue forecasting in dark mode](docs/screenshots/revenue-forecast-dark.png) · [Mobile sign-in](docs/screenshots/mobile-sign-in.png)

## Features

| Feature | What it does |
| --- | --- |
| Accounts and private datasets | Register, sign in and manage your own CSV and Excel imports. |
| Financial dashboard | View revenue, expenses, profit, margins and product performance. |
| Revenue forecasting | Estimate future revenue using monthly history and compare validation error against a baseline. |
| Anomaly detection | Identify unusual historical periods using Isolation Forest. |
| Business recommendations | Review rule-based suggestions based on observed financial patterns. |
| Local knowledge assistant | Ask preset sample-business questions or retrieve general guidance using TF-IDF, without an external AI API. |
| Reports and interface | Download CSV, print or save as PDF, filter products, and switch between light and dark themes. |

## Install and run

**First-time users:** Follow the [complete installation guide](docs/local-installation.md) for Windows, macOS and Linux. You only need Docker, a browser, a text editor and internet access for the initial build. VS Code is optional.

### Quick start

1. Install and start [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows/macOS) or Docker Engine with the Compose v2 plugin (Linux).
2. [Download the ZIP](https://github.com/riznysm/Bizavaliq/archive/refs/heads/main.zip), extract it and open a terminal in the folder containing `compose.yaml`.
3. Copy `.env.example` to `.env` if it does not already exist. Edit the file in a text editor, filling in `DB_PASSWORD` and `POSTGRES_PASSWORD` with two different strong random alphanumeric passwords. These are file settings, not terminal commands. Keep the file private.
4. Ensure port 8000 is free and choose an unused Compose project name if you already have an installation. Use the same project name every time. Run these commands in order:

   ```sh
   docker compose -p bizavaliq-final config --quiet
   docker compose -p bizavaliq-final build migrate
   docker compose -p bizavaliq-final up -d
   docker compose -p bizavaliq-final ps -a
   ```

5. Expect a healthy database, a migration service that exited with code 0 and a running app. Check [readiness](http://127.0.0.1:8000/health/ready), then open **http://127.0.0.1:8000** on your computer.

The link above is a local address: it works only on the computer running Bizavaliq. For detailed commands and troubleshooting, use the [installation guide](docs/local-installation.md).

### Reopen with one click (Windows)

After the first successful installation, start Docker Desktop and double-click [`Start-Bizavaliq.bat`](Start-Bizavaliq.bat) inside the extracted project folder. It starts the existing Compose application, checks readiness and opens your default browser. It uses its own folder, so you do not need to edit a personal Windows path.

To launch from the desktop, right-click the batch file and choose **Show more options → Send to → Desktop (create shortcut)**. Keep the original batch file in the project folder. If you chose a different Compose project name, update the project name in the batch file to match.

The portable launcher is a convenience script; it has not been independently tested on Windows. See the [launcher instructions](docs/local-installation.md#optional-one-click-startup-on-windows) for details.

On any supported operating system, you can also start or stop from the project folder:

```sh
docker compose -p bizavaliq-final up -d
docker compose -p bizavaliq-final down
```

Your local accounts and imported datasets persist in the named database volume. Do not add `-v` to the down command; this can delete the stored data.

## Try the application

1. Create an account and sign in.
2. Open **Datasets → Use sample CSV**, enter a dataset name and select **Import dataset**. You can also [download the sample CSV](frontend/public/sample-sales.csv).
3. Review the financial dashboard, filter products and export a CSV or print to PDF.
4. In the history analysis section, choose **Try sample data** to explore forecasting and anomaly detection.
5. Try the local knowledge assistant, switch themes and sign out.

### Supported data

| Workflow | File format | Required columns |
| --- | --- | --- |
| Product summary | CSV or XLSX | `name,revenue,expenses` |
| Historical analysis | CSV | `date,name,revenue,expenses` |

Historical analysis requires 24–120 consecutive months, using dates such as `2024-01-01`. A product summary is not a time series. Imported product summaries are stored per account; historical analysis results are returned to the browser without persisting the raw history file.

## How it works

```mermaid
flowchart LR
  U["React workspace"] --> A["FastAPI"]
  A --> P["PostgreSQL"]
  A --> M["Financial analysis and ML"]
  A --> K["Local knowledge retrieval"]
```

| Layer | Technology |
| --- | --- |
| Frontend | React, TypeScript, Vite, IBM Plex Sans |
| Backend | Python, FastAPI, Uvicorn |
| Database | PostgreSQL, Psycopg, SQL migrations |
| Analytics and ML | Decimal, Pandas, NumPy, scikit-learn |
| Local AI | TF-IDF, cosine similarity and rule-based guidance |
| Delivery | Docker, Docker Compose, GitHub Actions |

Revenue forecasting uses chronological validation, comparing linear regression with a baseline. Isolation Forest flags unusual periods for human review. The local assistant retrieves guidance from a curated knowledge library; it is not a general-purpose generative AI chatbot. Optional Gemini and vector experiments are disabled by default.

## Repository layout

| Path | Purpose |
| --- | --- |
| `frontend/` | React interface, sample CSV and browser tests |
| `backend/` | API, authentication, data access, analytics and ML |
| `database/` | Five SQL migrations and schema checks |
| `docs/` | Installation, architecture, security and design documentation |
| `.github/workflows/` | Automated CI |
| `Dockerfile`, `compose.yaml`, `.env.example` | Local setup |
| `Start-Bizavaliq.bat` | Windows startup shortcut target |
| `render.yaml` | Optional hosting blueprint |

Original learning scripts in the backend are retained for educational reference; they are not required for the Docker application.

## Testing and security

The local application release passed the [backend, frontend and Docker CI checks](https://github.com/riznysm/Bizavaliq/actions/runs/48557404567), including Chromium browser testing. The earlier engineering review recorded 83 backend tests, 18 live HTTP checks and two Chromium scenarios. See [verification results](docs/PROGRESS.md) for scope and limitations.

Security measures include Argon2id password hashing, revocable sessions, account-specific dataset authorization, upload limits and separate PostgreSQL owner/runtime roles. The application is an educational project, not a production financial advisory service.

## Documentation

- [Installation and troubleshooting](docs/local-installation.md) — first-time setup, daily startup and safe shutdown.
- [Architecture and model methodology](docs/architecture.md) — components, schema and analytical approach.
- [Developer setup and testing](docs/developer-setup.md) — native Python/Node/PostgreSQL setup and test commands.
- [Security and privacy](docs/security.md) — controls and known limitations.
- [Design research](docs/design.md) — interface decisions.
- [Deployment](docs/deployment.md) — optional cloud configuration.
- [Engineering review and verification](docs/PROGRESS.md) — recorded results and outstanding checks.

## Run from source

Developers who prefer not to use Docker can follow the [native setup instructions](docs/developer-setup.md#run-from-source).

## Status and limitations

The full application is available for local use. Public hosting stopped when the free hosting provider required payment information; no public demo URL was created. The Linux CI has passed, but full fresh Windows and macOS verification has not been independently recorded. Forecasts are estimates, not guarantees. Email verification, MFA, account recovery and self-service account/dataset deletion are not implemented. Use synthetic data for public demos.

## Author

**Mohamed Rizny** — B.Sc. (Hons.) in Management & Information Technology, University of Kelaniya, Sri Lanka.

[GitHub](https://github.com/riznysm) · [Portfolio](https://riznysm.me)

IBM Plex Sans and the linked dependencies have their own licenses. No project license has been selected by the author.
