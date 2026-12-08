# AURA

AURA turns a goal into a five-step plan, suggests sessions before the deadline, and uses task outcomes to adjust future plans. The workspace has a React dashboard, an authenticated FastAPI API, Neon PostgreSQL storage, and optional Google Calendar sync. Groq provides goal-specific breakdowns. Mock mode uses deterministic templates and requires no AI credentials.

## Run locally

Use Python 3.12 and Node.js 22.12 or newer. Run the commands below from the repository root in two terminals.

```bash
python -m venv .venv
```

Activate the virtual environment with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell. Then install the backend dependencies.

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` in the repository root. On Windows, use `Copy-Item .env.example .env` if you do not already have `.env`. Add any missing variables to an existing file and keep your values.

| Variable | Value |
| --- | --- |
| `DATABASE_URL` | Required. Open your Neon project, choose **Connect**, select the branch, database, and role, and copy the PostgreSQL URL into `.env`. Use the pooled URL for the app and retain the TLS query options Neon provides. |
| `DATABASE_DIRECT_URL` | Optional. Copy the URL with **Connection pooling** off for migrations against the same branch and database. Alembic uses `DATABASE_URL` when this variable is unset. For a small local setup, a single direct URL in `DATABASE_URL` also works. |
| `SECRET_KEY` | Required for accounts. Use your existing JWT signing key or generate a new one locally with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. |
| `AURA_PLANNER` | Set to `groq` for live planning or `mock` for the demo. When omitted, AURA uses Groq if a key is configured and mock mode otherwise. |
| `GROQ_API_KEY` | Required only in Groq mode. |
| `GROQ_MODEL` | Optional model override. Defaults to `openai/gpt-oss-120b` on Groq. |
| `AURA_FRONTEND_URL` | Frontend origin for CORS and Google Calendar redirects. Locally use `http://127.0.0.1:5173`. |

If you need a Neon project, create one in the Neon Console, then use **Connect** to get the URL. Enter credentials only in your local backend `.env` or Render's environment settings. On PowerShell you can also set `$env:DATABASE_URL` in the current terminal. On Bash use `export DATABASE_URL` with your value. The backend keeps a small connection pool with connection checks and a startup connection timeout. [Neon connection guide](https://neon.com/docs/connect/connect-from-any-app) · [Pooling and migration URLs](https://neon.com/docs/connect/connection-pooling)

Start the backend.

```bash
python -m alembic upgrade head
python -m uvicorn backend.main:app --reload --no-access-log
```

Start the frontend in the second terminal.

```bash
npm --prefix frontend ci
npm --prefix frontend run dev
```

Open [the app](http://127.0.0.1:5173), [interactive API docs](http://127.0.0.1:8000/docs), or [API health](http://127.0.0.1:8000/health). The frontend's Vite proxy forwards local API requests to FastAPI.

### Try the demo

1. Set `AURA_PLANNER=mock`, start the app, and create an account.
2. Choose **Try an example**, then **Generate plan**. The example pre-fills a Python goal and a two-week deadline.
3. Open **Log outcome** on a task. Save **Partial** or choose **Too long** for session length. You can add actual minutes and a note.
4. Open **Reflection**. AURA shows the outcomes and the session-length change it will apply.
5. Create another goal with a 45-minute session limit. The new plan will suggest 25-minute sessions.

AURA reads up to 12 recent outcomes for the signed-in account. Structured session-length feedback takes priority for each task, and partial or skipped tasks without that rating count toward shorter sessions. The default is 45 minutes. When the shorter signals match or exceed the longer signals, AURA uses 25 minutes. When longer signals dominate, it uses up to 60 minutes. The goal's session limit and time available before the deadline can shorten those suggestions. Notes and actual minutes are saved with the outcome for review. Saving edits refreshes planned sessions and preserves recorded outcomes and manually rescheduled tasks.

### Existing AURA database

The first Alembic revision adopts existing tables and creates missing tables. The second adds goals and new task and outcome fields. Existing accounts, standalone tasks, and records remain available through their original endpoints. The React workspace shows goals created through the new workspace API. To verify an upgrade on your own data, run the migration on a Neon branch first.

## Google Calendar

Create a Google Cloud OAuth client of type **Web application**, enable the Google Calendar API, and configure the consent screen. If the app is in testing, add the Google account you will use to the test user list. Add an authorized redirect URI that exactly matches `GOOGLE_REDIRECT_URI`. [Google OAuth setup](https://developers.google.com/identity/protocols/oauth2/web-server)

Set these backend variables and restart FastAPI.

| Variable | Value |
| --- | --- |
| `GOOGLE_CLIENT_ID` | OAuth web application client ID |
| `GOOGLE_CLIENT_SECRET` | OAuth web application client secret |
| `GOOGLE_REDIRECT_URI` | `http://127.0.0.1:8000/auth/google/callback` locally, or your Render origin followed by `/auth/google/callback` |
| `GOOGLE_TOKEN_ENCRYPTION_KEY` | Stable Fernet key. Generate it locally with `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`. |

Sign in to AURA, open **Calendar**, and choose **Connect Google Calendar**. The calendar icon on a planned or rescheduled task syncs it to your primary calendar. After rescheduling, use the same icon to update the existing event. Disconnecting removes AURA's saved authorization. Events already in Google Calendar remain available there.

## Deploy to Render and Vercel

- **Render** imports the root `render.yaml` as a Blueprint. Set `DATABASE_URL`, `GROQ_API_KEY`, and `AURA_FRONTEND_URL` in Render. The Blueprint generates `SECRET_KEY`. Add `DATABASE_DIRECT_URL` and Google Calendar variables in the dashboard when applicable. The start command runs Alembic, then starts FastAPI. The health check uses `/health`. [Render FastAPI guide](https://render.com/docs/deploy-fastapi)
- **Vercel** imports the same repository with **Root Directory** set to `frontend` and the **Vite** preset. Set `VITE_API_URL` in Vercel to the HTTPS Render origin and deploy. Set Render's `AURA_FRONTEND_URL` to the resulting HTTPS Vercel origin, then restart or redeploy the API. `VITE_API_URL` is the only frontend environment variable. [Vite on Vercel](https://vercel.com/docs/frameworks/frontend/vite)

## Verify

```bash
python -m pytest -q backend
npm --prefix frontend run build
```

The backend test suite uses isolated test databases. Use a migrated Neon development branch to check your live connection, and test Groq and Google Calendar with your own credentials. Future additions include reminders, document context, and automatic calendar updates.
