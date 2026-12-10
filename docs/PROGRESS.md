# Bizavaliq release review and progress

- **Baseline** · `31ada5f79b8a62260b250883596c4f9c6ea3a454`
- **Review branch** · `codex/bizavaliq-release`
- **Reviewed** · 10 December 2026

The release branch was reviewed in [pull request #1](https://github.com/riznysm/Bizavaliq/pull/1), which is now merged into main. The verified release files were transferred to GitHub with matching Git tree hashes.

## Before and after

| Area | Baseline | Release branch |
|---|---|---|
| Existing application | Private dataset libraries, financial reporting, dated history analysis, local knowledge, optional cloud experiments, light and dark modes | Original workflows retained. XLSX ownership verified across two users. The forecast puts the input source and history length beside its heading, and the local knowledge UI describes its retrieval source. |
| Fresh database | Account and session SQL expected an existing dataset schema and runtime role | Versioned SQL starts from an empty PostgreSQL database, records executed migrations in a ledger, preserves pre-existing rows, and grants a restricted runtime role. |
| Security | Argon2id, session digests, owner checks, origin checks, and local cookies | Exact production origins, Secure cookies, HSTS/CSP, body and workbook limits, account request limits, bounded password hashing, and verified PostgreSQL TLS. |
| Packaging | Two app images, a localhost API URL, and a host PostgreSQL prerequisite | One same-origin release image. Compose declares PostgreSQL, migrations, and web service. A Render Free configuration is present for authorized provisioning. |
| Quality | Backend CI ran one test module. Frontend lint/build and Docker image builds were configured. | Backend suite with a real PostgreSQL service, frontend lint/build and dependency audits, plus browser smoke tests against Compose in GitHub Actions. |
| Documentation | Short README with a manual database prerequisite and obsolete Gemini wording | Supported installation and test instructions, screenshots, schema, model methodology, security findings, and cloud setup. Personal training and recording materials accompany the review separately. |

## Verified evidence

| Check | Result |
|---|---|
| Fresh source installation | Separate checkout and new Python environment, Python 3.14.10, Node 24, PostgreSQL 17.12. Runtime dependency installation and `pip check` succeeded. Frontend installed from the lockfile, linted, type-checked and built. |
| Database migrations | Applied all five files to empty PostgreSQL databases. A second run reported no pending migrations. The runtime role could use app tables and was denied schema creation, migration schema access, and dataset deletion. |
| Backend suite | 83 passed, including real CSV/XLSX imports, exact money values, authorization, invalid inputs, hosted-demo limits, forecasting, local retrieval, and session lifecycle. Pytest also reported ten passing subtests and an upstream TestClient deprecation warning. |
| Live HTTP suite | 18 passed, one live cloud-AI test skipped by design. Separately exercised the user-supplied historical CSV path and confirmed that the account and imported dataset were still available after restarting the app. |
| Local production profile | HTTPS with a disposable trusted certificate. Verified Secure/HttpOnly/SameSite cookies, revocation, origin handling, HSTS, CSP, auth throttling, database TLS/CA checks, and restricted database grants. |
| Browser | Two Chromium scenarios passed. Browser verification included signed-out and private workspace flows, one-click sample selection and import, responsive reflow at 1440, 768, 360 and 320 CSS px, light/dark modes, CSV export and Chromium-generated PDF output, sample forecast, local knowledge, logout, and automated axe WCAG rules on the exercised views. Screenshots are in `docs/screenshots/`. |
| Security tooling | Python dependency audit and npm audit reported no known vulnerabilities for checked dependencies. Gitleaks scanned the tracked snapshot and reachable Git history; no findings. The tracked sample and screenshot contents were reviewed as synthetic. Automated scanning has coverage limits. |
| Configuration | Docker Compose config and actionlint passed locally. [GitHub Actions](https://github.com/riznysm/Bizavaliq/actions/runs/48547395130) built the Docker image, started a fresh Compose database and app with demo limits enabled, and passed both Chromium scenarios. |

## Final project review

| Area | Finding |
|---|---|
| First use | The verified ZIP includes the README, the Compose file, and placeholder settings. A new user can register locally, sign in, and select the bundled CSV without preparing a dataset. |
| Authentication and isolation | Local HTTPS tests verified cookie flags, origin checks and session revocation. PostgreSQL-backed API tests verified cross-account isolation and ownership of imported CSV and XLSX records. |
| Analytics and exports | Financial calculations, historical forecasting, and local knowledge passed their tests. Browser checks exercised CSV download and PDF rendering. Synthetic forecasting results do not establish accuracy on real business data. |
| Demo controls | The demo profile limits registrations to 100 accounts, each account to four datasets, and each dataset to 500 products. API tests reject excess accounts and imports. The Docker browser job ran with demo mode enabled. |
| Cloud database | The separate Neon Free project in Singapore contains all five migrations. A smoke transaction exercised the restricted role's import and session permissions and rolled back its records. |
| Deployment blocker | Render returned HTTP 402 for the Free service request and required payment information. No service was created. The database runtime role was returned to `NOLOGIN` with no password. There is no verified public URL or Render-to-Neon runtime connection. |
| Public deployment readiness | Local and container checks passed. Public HTTPS, real hosting memory and cold starts, end-to-end browser workflows on Render, and deployment at the actual plan limits still require verification. The PR has been merged for the local release; public hosting remains unverified. |

Use synthetic data when recording or sharing the app. Keep cloud AI disabled. See the [hosting runbook](deployment.md) and [security limitations](security.md).

## Resume checklist

- [x] Audit the original repository and verify its baseline.
- [x] Preserve the original project and make local release commits.
- [x] Test source installation, database migrations, production configuration, and browser flows.
- [x] Prepare README, architecture and design notes, security review, learning report and video recording materials.
- [x] Push the approved release branch and open the draft pull request.
- [x] Confirm GitHub Actions and Docker runtime results.
- [x] Provision and verify the restricted Neon database.
- [x] Attempt the authorized Render Free deployment and stop when payment information is required.
- [ ] Confirm Free provisioning without payment details, then deploy and run the public HTTPS checks.

## Local release handoff

The application and installation documentation were merged into `main` after the [release branch CI run](https://github.com/riznysm/Bizavaliq/actions/runs/48556536472) completed successfully in all three jobs. The default branch now contains the full local application. Download its source ZIP or follow the [beginner installation guide](local-installation.md). A fresh Windows/macOS installation and public hosted HTTPS checks are still outstanding. No public service has been deployed. The local release is not a claim of commercial production readiness.
