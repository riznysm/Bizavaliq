# Deployment and hosting

The default release path is a local, same-origin build. The optional cloud path pairs a Render Free web service with a separate Neon Free database. Account eligibility, limits, and regional capacity can change. Check the current console at provisioning and stop if it requires payment information or billing.

## Current status

The separate Neon Free database has all five Bizavaliq migrations. The restricted application role was returned to `NOLOGIN` with no password after Render rejected creation of the Free web service and requested payment information. No Render service was created. The public URL, Render-to-Neon connection, and browser workflows on Render remain unverified. The local Docker path is available.

## Hosting options reviewed

| Provider | Recurring limits and compatibility | Account and operating constraints |
|---|---|---|
| [Render Free web service](https://render.com/docs/free) · [Pricing](https://render.com/pricing) · [Docker hosting](https://render.com/hosting/docker) | 750 free instance-hours per workspace per month. Docker, managed HTTPS, GitHub, build checks, and selectable regions including Singapore. The small Free instance must be measured with the actual workloads. Disk is ephemeral, and Render's own 1 GB Free Postgres expires after 30 days. | Render advertises signup without a card. Creating a Free web service in this workspace returned a payment-information requirement on 10 December 2026. Without a payment method, exhausting included bandwidth suspends free services for the billing period. Exhausting build minutes disables new builds. Idle web services sleep after 15 minutes. |
| [Neon Free](https://neon.com/pricing) · [Secure connections](https://neon.com/docs/connect/connect-securely) · [Regions](https://neon.com/docs/introduction/regions) | The published Free pricing page lists 100 compute-unit hours, 1 GB storage and 5 GB egress per project. The database persists independently of a sleeping web service. Use PostgreSQL with verified TLS. Choose a nearby available region. | The pricing page advertises no card and no time limit for its Free plan. Compute can scale to zero. Confirm the current project allowance before deployment. |
| [Google Cloud Run](https://cloud.google.com/run/pricing) · [Free Tier rules](https://docs.cloud.google.com/free/docs/free-cloud-features) | Request-based tier includes the equivalent of 180,000 vCPU-seconds, 360,000 GiB-seconds and two million requests at the reference region's rates. Docker and managed HTTPS work. A database, artifact storage, GitHub build integration, and outbound networking are separate considerations. | An active Cloud Billing account is required for a user-managed deployment. Usage outside allowances may be charged. |
| [Oracle Cloud Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm) · [Account FAQ](https://www.oracle.com/cloud/free/faq/) | Linux VMs allow Docker and durable block volumes. The current official resource page lists up to two AMD micro instances or Ampere A1 limits equivalent to 2 OCPUs with 12 GB RAM. HTTPS, backups, OS upgrades, and continuous deployment require management. | Signup verification uses a payment card in ordinary cases. Home-region capacity can prevent provisioning, and Oracle can reclaim idle compute. |
| Local source or Compose | Docker or native Python, a real PostgreSQL database, and persistent local records. No provider limits or external account. | Local development uses loopback HTTP. Access depends on the machine running. A recorded demo works without any public hosting. |

## Set up Render and Neon after release approval

1. In Neon, create a **new** project on the Free plan. Select a suitable region and leave prior RAG databases untouched. Use the new database's direct owner connection and the provider's TLS parameters. Keep this owner connection in a private migration session only.
2. With an owner `psql` session connected to the new database, create a restricted login using `CREATE ROLE bizavaliq_app LOGIN;` followed by `\password bizavaliq_app`. The command prompts for a separate password. Create the role through SQL so it does not receive the management privileges associated with provider-console-created roles. If needed, confirm membership with `\du bizavaliq_app`.
3. Set `BIZAVALIQ_ENV=production` and `BIZAVALIQ_MIGRATION_URL` to the **direct owner** connection in the private migration process. Run `python -m backend.setup_database` twice. The second run must report that the database is up to date. Supply `BIZAVALIQ_DB_SSLROOTCERT` with the path to a trusted CA bundle if the machine's libpq cannot use its system CA bundle.
4. Validate the application-role connection. It should connect over TLS, read application tables, and be denied DDL and access to the migration ledger. Build the restricted role's URL using the same host and database, with its own reusable secret stored only in Render's environment settings. URI passwords containing reserved characters require percent encoding.
5. Import `render.yaml` as a Blueprint from the approved GitHub branch. Review the web service's runtime, region, and **Free** plan before confirming. Enter the restricted role's URL as `DATABASE_URL`. Set `BIZAVALIQ_TRUSTED_ORIGINS` to the final HTTPS origin, for example `https://bizavaliq-example.onrender.com`, with no trailing slash. If the console allocates a different hostname, update this field and redeploy. Keep the owner URL and experimental AI keys out of Render.
6. Check `/health/live` and `/health/ready`. The host uses liveness so its routine probes do not keep Neon compute active. Readiness independently checks the application tables. In a fresh browser, verify HTTPS, Secure and HttpOnly cookies, registration, login, CSV and XLSX imports, dashboards, forecasts, CSV export, logout, and persistence after the app restarts. Use synthetic accounts and datasets.
7. Render's [checks-pass deploy policy](https://render.com/docs/blueprint-spec#autodeploytrigger) waits for GitHub checks on the linked branch. Apply later SQL migrations as an owner before compatible app changes go live. Keep an eye on Render memory, build minutes, and egress, and Neon storage and compute hours. Use the provider console to confirm the selected plan and usage. Free plan terms can change.

## Environment variables

| Variable | Scope and purpose |
|---|---|
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Native and Compose development connection. |
| `POSTGRES_PASSWORD` | Local Compose administrator initialization. |
| `DATABASE_URL` | Restricted PostgreSQL URL. Required in production and takes precedence over individual variables. |
| `BIZAVALIQ_MIGRATION_URL` | Owner connection for the migration command. |
| `BIZAVALIQ_DB_SSLROOTCERT` | Optional trusted CA bundle path for production TLS verification. |
| `BIZAVALIQ_DEMO_MODE` | Set to `true` for the hosted demo. Limits the database to 100 accounts, four datasets per account and 500 product rows per dataset. |
| `BIZAVALIQ_ENV` | Set to `production` for Secure cookies, HSTS, full database TLS and disabled public API docs. |
| `BIZAVALIQ_TRUSTED_ORIGINS` | Comma-separated exact origins. Required in production. Only HTTPS origins are accepted there. |
| `BIZAVALIQ_FRONTEND_DIR` | Directory containing a production Vite build. Set by the Docker image. |
| `PORT` | Container listener port, supplied by Render or falling back to 8000. |
| `VITE_API_URL` | Optional build-time frontend override. Omit for the supported same-origin deployment. Separate-origin cookies remain subject to browser SameSite restrictions. |
| `BIZAVALIQ_CLOUD_AI`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_FALLBACK_MODEL` | Optional, default-off API experiments. |
| `BIZAVALIQ_VECTOR_ENABLED`, `RAG_DATABASE_URL` | Optional vector experiment. A dedicated vector database and additional setup are needed. |

Keep configuration files with real credentials out of Git. Use GitHub's protected branch checks when the project moves beyond the local review stage.
