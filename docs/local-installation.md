# Install and use Bizavaliq locally

This guide is for a first-time user. No AI account, API key, cloud database or paid hosting service is needed. Docker runs the web application, PostgreSQL and database migrations on your computer. The application is available only on the local loopback address by default.

**Verification:** The release passed the [Linux Docker CI and Chromium tests](https://github.com/riznysm/Bizavaliq/actions/runs/48557404567), including a clean database and application startup. The Windows and macOS instructions below have been checked against the repository configuration but have not yet been verified on fresh Windows or macOS machines. See the [release review](PROGRESS.md) for evidence and limitations.

## 1. Install the prerequisites

- Windows or macOS: install [Docker Desktop](https://www.docker.com/products/docker-desktop/) for your operating system and start it. Follow the [official Windows](https://docs.docker.com/desktop/setup/install/windows-install/) or [macOS](https://docs.docker.com/desktop/setup/install/mac-install/) prerequisites, including virtualization and WSL 2 on Windows if applicable. Use Linux containers. Check Docker Desktop's license eligibility for your use.
- Linux: install [Docker Engine](https://docs.docker.com/engine/install/) and the [Compose v2 plugin](https://docs.docker.com/compose/install/linux/). Start the Docker service and make sure your user has authorized access to the daemon.
- Have a web browser, a text editor, internet access for the initial build, and enough free disk space for the downloaded images and build cache.

Python, Node.js, PostgreSQL, pgAdmin and Git do not need to be installed separately for the ZIP/Docker method. A native development setup is described in the [developer setup guide](developer-setup.md#run-from-source).

Open Windows PowerShell (or a VS Code PowerShell terminal), Terminal on macOS, or your Linux shell. Run:

```sh
docker --version
docker compose version
docker info
```

The first two commands should show version information and the third should show Docker server information without a connection error. If Docker cannot connect to its engine, start Docker Desktop or the Linux Docker service before continuing.

## 2. Download and extract the correct version

1. Open the [GitHub repository](https://github.com/riznysm/Bizavaliq) on its default main branch and choose **Code → Download ZIP**, or [download the main branch ZIP directly](https://github.com/riznysm/Bizavaliq/archive/refs/heads/main.zip).
2. On Windows, right-click the downloaded ZIP, choose **Extract All**, and extract it. On macOS, double-click the ZIP in Finder; on Linux use your archive manager. Do not run the application from inside the compressed archive.
3. Move or rename the extracted project folder to a convenient location. Keep any earlier Bizavaliq installation intact. A suggested Windows path is `C:\Users\<your-user-name>\Bizavaliq-Final`.
4. Open a terminal in the folder that directly contains `compose.yaml`, `Dockerfile`, `README.md`, `.env.example`, and the `backend`, `frontend`, and `database` directories. If the extraction created a nested folder, enter the inner project folder.

For example, on Windows (assuming you moved the folder to your user profile):

```powershell
Set-Location "$HOME\Bizavaliq-Final"
Test-Path .\compose.yaml
Test-Path .\.env.example
Test-Path .\README.md
```

On macOS or Linux (assuming the folder is in your home directory):

```sh
cd "$HOME/Bizavaliq-Final"
ls -l compose.yaml .env.example README.md
```

The Windows checks should all return `True`; the Unix command should list the three files. Adjust the path if you extracted elsewhere.

If you prefer Git instead of a ZIP, clone the main branch explicitly into a new folder:

```sh
git clone --branch main https://github.com/riznysm/Bizavaliq.git Bizavaliq-Final
cd Bizavaliq-Final
```

## 3. Keep this installation separate

This guide consistently uses the Compose project name `bizavaliq-final` to isolate its containers, network and named database volume from the default Compose project, `bizavaliq`. Check existing projects with:

```sh
docker compose ls -a
docker volume ls
docker ps
```

If you already use `bizavaliq-final` for another installation, choose a new unused project name and substitute it for every `-p bizavaliq-final` in this guide. Do not overwrite an older folder or its .env file. The application image tag `bizavaliq:local` is shared across Compose projects on the same Docker engine; rebuilding it may change which image an older project uses when its containers are recreated. Project names isolate databases, not that image tag. Stop the older application before running this one, and retain its source and configuration.

The app binds to `127.0.0.1:8000`. Only one process can listen on that address and port at a time. Check before starting:

Windows PowerShell:

```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
```

macOS or Linux (if lsof is installed):

```sh
lsof -nP -iTCP:8000 -sTCP:LISTEN
```

If a listener appears, identify it and stop the old application normally (Ctrl+C in its running terminal or stop its specific Docker container/project). Do not terminate an unfamiliar process or delete a volume. Also inspect `docker ps` for published ports.

## 4. Configure local database passwords

Create the local configuration once. If .env already exists for this installation, preserve it rather than replacing it.

Windows PowerShell:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

macOS or Linux:

```sh
if [ ! -f .env ]; then (umask 077; cp .env.example .env); fi
```

Open .env in your preferred text editor. Find the following two existing lines and fill in their values:

```dotenv
DB_PASSWORD=
POSTGRES_PASSWORD=
```

Use two different strong random alphanumeric passwords, preferably generated by a password manager. Do not use blank values, examples from the internet, or your future application account password. `POSTGRES_PASSWORD` belongs to the local database administrator and `DB_PASSWORD` belongs to the restricted application role. Save the file as .env, not .env.txt. Leave the remaining example settings unchanged for local Docker use; do not add a Neon URL or API key.

Run:

```sh
docker compose -p bizavaliq-final config --quiet
```

Successful validation normally produces no output. A missing-variable error means you should check that the two passwords were saved. Avoid sharing the full output of `docker compose config`, as it can include resolved credentials.

## 5. Build and start the application

From the same folder, execute these commands in order:

```sh
docker compose -p bizavaliq-final build migrate
docker compose -p bizavaliq-final up -d
docker compose -p bizavaliq-final logs migrate
docker compose -p bizavaliq-final ps -a
```

The first build downloads dependencies, builds the React frontend and installs the Python runtime into a single application image. Compose starts PostgreSQL, runs the migration job and starts the web app after migrations succeed. The initial database setup creates the restricted application role automatically. No manual SQL is needed for this method.

Expected results (names and wording can vary by Compose version):

| Service | Expected result |
| --- | --- |
| db | Running and healthy |
| migrate | Exited (0); logs show applied migrations or Database is up to date. |
| app | Running; port 127.0.0.1:8000 published |

An exited migration service with exit code 0 is normal. If it exits with a nonzero code, inspect the migration logs and resolve the error before proceeding.

Open [the readiness endpoint](http://127.0.0.1:8000/health/ready) in your browser. An HTTP 200 response indicates the database readiness check passed. You can also check it from a terminal:

Windows PowerShell:

```powershell
(Invoke-WebRequest -Uri http://127.0.0.1:8000/health/ready).StatusCode
```

macOS or Linux:

```sh
curl --fail http://127.0.0.1:8000/health/ready
```

If the app has just started, allow startup to finish and retry. Do not proceed if readiness fails persistently.

## 6. Create your first report

1. Open [Bizavaliq](http://127.0.0.1:8000) in your browser. Use this exact address rather than a different host name.
2. Choose **Create an account**, enter your details, create an application password, then sign in. This local account is separate from GitHub and the database administrator.
3. Open **Datasets**, choose **Use sample CSV**, enter a dataset name if requested, then choose **Import dataset**.
4. Review revenue, expenses, profit, profit margin and product performance. Try filtering and sorting. Export CSV or select **Print / Save PDF** and choose Save as PDF in the browser print dialog.
5. In the history analysis section choose **Try sample data** to explore forecasting and anomalies. The product-summary CSV does not contain a time series. Custom forecasting data requires a separate history file with consecutive monthly observations as documented in the [README](../README.md#try-the-application).
6. Try the local business knowledge assistant. Switch themes and sign out when finished.

Use synthetic data when recording a public demonstration. Local forecasts are educational estimates, not guaranteed business outcomes. The assistant uses a curated knowledge library and does not require an external AI service.

![Example dashboard using synthetic data](screenshots/business-overview.png)

## 7. Stop and restart safely

To stop the local app (run from the same folder, with the same project name):

```sh
docker compose -p bizavaliq-final down
```

To use it again, start Docker and run:

```sh
docker compose -p bizavaliq-final up -d
```

Open http://127.0.0.1:8000 and sign in with your existing local account. The named PostgreSQL volume persists across ordinary shutdowns. Keep your .env file and passwords unchanged unless you intentionally rotate the database credentials.

**Data safety:** Do not add `-v` to the down command. That option removes named volumes and can permanently delete your accounts and imported datasets. Do not use Docker volume pruning or factory reset as troubleshooting shortcuts. Moving the source folder does not back up the PostgreSQL volume; back up any valuable data before maintenance or upgrades.

### Optional: one-click startup on Windows

After completing the first-time installation and confirming readiness, start Docker Desktop and double-click [`Start-Bizavaliq.bat`](../Start-Bizavaliq.bat) in the project folder. The script uses its own location, starts the existing application without rebuilding, checks the local readiness endpoint, and opens your default browser. No VS Code or manual terminal commands are required for this daily startup.

To place an icon on your desktop:

1. Locate the batch file inside the extracted project folder.
2. Right-click it and choose **Show more options → Send to → Desktop (create shortcut)** (or create a shortcut manually).
3. Double-click the desktop shortcut whenever Docker Desktop is running.

Do not move the original batch file out of the project folder. If you have a custom Compose project name, edit the `set "PROJECT=bizavaliq-final"` line in the batch file using Notepad to match your installation. The launcher does not create an environment file or replace first-time installation. The original personal-path launcher was reported to work by the project author; this portable version has not been independently executed on Windows.

Use the shutdown command above to stop the app and retain your named database volume.

## 8. Troubleshooting

| Symptom | What to check |
| --- | --- |
| Docker command not found | Install Docker for your operating system and reopen your terminal. |
| Cannot connect to Docker engine | Start Docker Desktop or the Linux service and check daemon permissions. |
| Compose file not found | Enter the extracted project folder that contains compose.yaml. |
| Missing password variable | Check .env (not .env.txt) and ensure both required values are set. |
| Port 8000 already allocated | Identify and stop the old application or container using that port. |
| Build fails | Read the build error and check internet access, disk space and Docker resources. Retry after addressing the cause. |
| Database migration exits nonzero | Check db and migrate logs; do not delete the volume to bypass an error. |
| Database authentication fails after editing .env | The existing volume retains its initialized passwords. Restore the matching configuration or intentionally rotate the roles with the database owner. |
| App does not open or readiness fails | Check all three service states and their logs, then retry the exact loopback URL. |
| Sign-in or import returns 403 | Use the exact documented loopback origin. See the security and environment documentation for custom origins. |
| Forecast reports insufficient history | Use the sample history or supply a valid monthly history CSV; a product summary is not enough. |

Diagnostic commands:

```sh
docker compose -p bizavaliq-final ps -a
docker compose -p bizavaliq-final logs --tail=100 db
docker compose -p bizavaliq-final logs --tail=100 migrate
docker compose -p bizavaliq-final logs --tail=100 app
```

Before sharing logs, remove credentials, connection strings, private records and personal information. For further details see [architecture](architecture.md), [security](security.md) and [deployment](deployment.md). There is no hosted public demo at present; the local application is independent of Render and Neon.
