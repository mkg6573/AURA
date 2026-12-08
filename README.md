# AURA backend

AURA turns a goal into tasks and chooses an action for each one. When the user records an outcome, AURA saves the reward against the action and the task's original state. Later plans use that user's history to choose actions for similar tasks.

## Run locally

From the repository root, create a Python 3.12 virtual environment.

```shell
python -m venv venv
```

Activate it with `source venv/bin/activate` on macOS or Linux, or `.\venv\Scripts\Activate.ps1` in Windows PowerShell. Then install the dependencies.

```shell
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`. The default database is a local SQLite file. For PostgreSQL, set `DATABASE_URL` to your connection URL. Generate a signing key with the command below and put its output in `SECRET_KEY`. Set `GROQ_API_KEY` to your Groq API key to enable goal planning and reflection.

```shell
python -c "import secrets; print(secrets.token_urlsafe(48))"
python -m backend.database.create_tables
python -m uvicorn backend.main:app --reload
```

## Try the goal-to-learning loop

Open [the interactive API](http://127.0.0.1:8000/docs) once the server starts.

1. Register with `POST /users`. Select **Authorize** and enter your email in the username field and your password. This signs in through `POST /login`.
2. Send `{"user_input":"Prepare for an exam in 30 days, studying 2 hours daily, aiming for 80%."}` to `POST /goals`. Each returned task includes an ID, the chosen action, and its execution result. `GET /tasks` retrieves the saved schedule, duration, and parent task ID.
3. Use a task ID from the goal response to send `{"result":"completed","feedback":"The practice session helped."}` to `POST /tasks/{task_id}/outcome`. The accepted results are `completed` (+1), `skipped` (−0.5), and `failed` (−1). A second outcome for the same task returns HTTP 409.
4. Check `GET /outcomes`, then submit another goal. A task's `action_rewards` shows the average reward for each previously tried action in its `state_key`. The policy sometimes explores a different action. After five new outcomes, AURA attempts to save a reflection for the next planning request.

## Verify the backend

```shell
python -m pytest -q backend
```

Pytest creates temporary SQLite databases. The end-to-end test signs in through the API, submits two goals, and records outcomes between them. It supplies deterministic model responses so you can run the suite without provider credentials.
