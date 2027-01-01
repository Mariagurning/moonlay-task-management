# Taskora

Taskora is a personal and team task manager built with Next.js, TypeScript, FastAPI and PostgreSQL. Track Todo, In Progress and Done tasks in separate workspaces. Each new account starts with a private board.

## Run locally

Use Bash in Linux, WSL or GitHub Codespaces. The development environment used Python 3.14, Node.js 24 with npm, Docker and PostgreSQL 16. Start in the repository root.

### 1. Start PostgreSQL

For a fresh local setup, run the following once. The database password is for local development only.

```bash
docker run -d --name moonlay-db \
  -e POSTGRES_USER=moonlay -e POSTGRES_PASSWORD=moonlay_dev \
  -e POSTGRES_DB=task_db -p 127.0.0.1:5432:5432 \
  -v moonlay_data:/var/lib/postgresql/data postgres:16
```

If the container already exists, use `docker start moonlay-db`. Wait until the following check reports that PostgreSQL accepts connections.

```bash
docker exec moonlay-db pg_isready -U moonlay -d task_db
```

### 2. Initialize a fresh database and start the API

Use the same database for Python and psql. Check any existing DATABASE_URL and backend/.env first. Run models.py, seed.py and workspace.sql once on a fresh database. For an existing workspace installation, activate the virtual environment and run only the uvicorn command. Back up legacy boards and decide ownership of existing tasks before migrating them.

```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
python -m pip install -r backend/requirements.txt
if [ ! -f backend/.env ]; then
  printf 'DATABASE_URL=postgresql+psycopg://moonlay:moonlay_dev@127.0.0.1:5432/task_db\nSECRET_KEY=%s\n' "$(python -c 'import secrets; print(secrets.token_hex(32))')" > backend/.env
fi
python backend/models.py
python backend/seed.py
docker exec -i moonlay-db psql -v ON_ERROR_STOP=1 -U moonlay -d task_db < backend/workspace.sql
python -m uvicorn main:app --app-dir backend --reload --host 0.0.0.0 --port 8000
```

Keep `backend/.env` private. The setup preserves an existing file. If you use another database, update its connection URL before creating the tables. Leave the API running. [Interactive API documentation](http://127.0.0.1:8000/docs)

### 3. Start the frontend

Open a second terminal at the repository root.

```bash
cd frontend
npm ci
npm run dev
```

Open [Taskora](http://localhost:3000) or the forwarded port 3000 in Codespaces. Next.js forwards requests under `/api` to FastAPI on port 8000. Keep forwarded ports private.

Sign in with **maria@example.com** and **Demo123!**. The seeded accounts **daniel@example.com** and **clara@example.com** share the same demo password. Use these accounts only for testing.

Choose **New Task**, enter a title, description and deadline, and select an assignee. Edit the task, change its status or confirm deletion. The theme picker saves your choice in the browser.

## API and tests

[Postman collection](docs/Taskora.postman_collection.json) · [ERD image](docs/Taskora-ERD.png) · [Editable diagram](docs/Taskora-ERD.drawio)


Run one folder at a time in Postman or use Newman with the API running.

```bash
npx --yes newman@6 run docs/Taskora.postman_collection.json --folder Core
```

- **Core** signs in as Maria, checks personal assignees, creates, edits, completes and deletes a task, then checks unauthenticated access. The optional deadline time uses HH:MM in WIB.
- **Workspace** creates a permanent test account and team, invites the account by email address, accepts the invitation and checks membership. Use a disposable database.
- **AI** requires a configured Gemini key. Saved responses are illustrative.

### Try a team

Register with POST /register or use the demo accounts. As Maria, create a team and invite daniel@example.com. As Daniel, open notifications and accept the in-app invitation. Switch between Personal and the team to check the task list, assignees and dashboard counts. Only the owner invites members.

Use POST /login and send `Authorization: Bearer <token>`. GET /workspaces lists memberships. POST /teams creates a team and POST /teams/{wid}/invite invites a registered email. GET /invitations lists pending invitations. POST /invitations/{iid} accepts or declines with a boolean `accept` field.

For team requests include `X-Workspace-Id: <team id>`. Omit it for personal requests. This applies to GET /users, GET and POST /tasks, PUT and DELETE /tasks/{task_id}, PATCH /tasks/{task_id}/status and POST /chat.

### Optional Taskora AI

Add `GEMINI_API_KEY` to `backend/.env` using your own key from [Google AI Studio](https://aistudio.google.com/api-keys). Restart FastAPI and open the chat button on the dashboard. Keep credentials out of Git. Core task management works without Gemini.

Gemini classifies the question and extracts a task title when needed. The backend queries the active workspace using SQLAlchemy and returns an Indonesian answer. Questions go to Gemini, so avoid sensitive details. Try “Berapa tugas yang sudah selesai?” or “Apa saja tugas yang deadline hari ini?”
