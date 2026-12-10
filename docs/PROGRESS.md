# Bizavaliq release review and progress

- **Baseline** · `31ada5f79b8a62260b250883596c4f9c6ea3a454`
- **Review branch** · `codex/bizavaliq-release`
- **Reviewed** · 10 December 2026

GitHub reported that the repository was already public. Its `main` and `release/v1.0` pointed to the baseline, and GitHub confirmed the baseline push CI workflow completed successfully. The current branch is local. Public push and pull request require Rizny's explicit approval.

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
| Backend suite | 81 passed, including real CSV/XLSX imports, exact money values, authorization, invalid inputs, forecasting, local retrieval, and session lifecycle. Pytest also reported ten passing subtests and an upstream TestClient deprecation warning. |
| Live HTTP suite | 18 passed, one live cloud-AI test skipped by design. Separately exercised the user-supplied historical CSV path and confirmed that the account and imported dataset were still available after restarting the app. |
| Local production profile | HTTPS with a disposable trusted certificate. Verified Secure/HttpOnly/SameSite cookies, revocation, origin handling, HSTS, CSP, auth throttling, database TLS/CA checks, and restricted database grants. |
| Browser | Two Chromium scenarios passed. Browser verification included signed-out and private workspace flows, responsive reflow at 1440, 768, 360 and 320 CSS px, light/dark modes, CSV export and Chromium-generated PDF output, sample forecast, local knowledge, logout, and automated axe WCAG rules on the exercised views. Screenshots are in `docs/screenshots/`. |
| Security tooling | Python dependency audit and npm audit reported no known vulnerabilities for checked dependencies. Gitleaks scanned the tracked snapshot and reachable Git history; no findings. The tracked sample and screenshot contents were reviewed as synthetic. Automated scanning has coverage limits. |
| Configuration | Docker Compose config and actionlint passed. Docker runtime could not be started in this environment because its socket and mount operations were denied. |

## Release decision

The local source installation is suitable for private portfolio review and synthetic demonstrations. The Render and Neon setup is documented but has not been provisioned. Cloud database roles and regional availability, the public HTTPS workflow, memory in the actual hosting environment, local Docker image execution, and hosted CI for this branch remain unverified.

Before a public release, rotate the previously shared local PostgreSQL password, approve the public branch and PR, and verify the GitHub Actions Docker job. If a hosted demo is needed, follow [the free hosting runbook](deployment.md), use synthetic data, and measure behavior at the actual service limits. Keep cloud AI disabled. Review the [security limitations](security.md) before enabling public registration.

## Resume checklist

- [x] Audit the original repository and verify its baseline.
- [x] Preserve the original project and make local release commits.
- [x] Test source installation, database migrations, production configuration, and browser flows.
- [x] Prepare README, architecture and design notes, security review, learning report and video recording materials.
- [ ] Obtain explicit approval for a public GitHub push and pull request.
- [ ] Confirm updated GitHub Actions and Docker runtime results.
- [ ] Provision and smoke-test a cloud deployment if approved and the providers meet the free-only requirement.
