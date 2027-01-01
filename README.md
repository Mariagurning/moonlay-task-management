# Taskora

Taskora is a shared task board built with Next.js, TypeScript, FastAPI and PostgreSQL. Sign in to create a task, assign it to a teammate and move it from **Todo** through **In Progress** to **Done**. The dashboard counts tasks by status. All signed-in users can view and manage the shared board.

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

### 2. Start the API

```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
python -m pip install -r backend/requirements.txt
if [ ! -f backend/.env ]; then
  printf 'DATABASE_URL=postgresql+psycopg://moonlay:moonlay_dev@127.0.0.1:5432/task_db\nSECRET_KEY=%s\n' "$(python -c 'import secrets; print(secrets.token_hex(32))')" > backend/.env
fi
python backend/models.py
python backend/seed.py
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

Import the collection into Postman and run it in order, or run the following from the repository root with the API running and demo accounts seeded.

```bash
npx --yes newman@6 run docs/Taskora.postman_collection.json
```

The collection uses `http://127.0.0.1:8000` by default. It signs in, selects an assignee, creates a test task, updates it, deletes it and verifies its removal. The last check expects an unauthenticated request to be rejected. A successful run has 10 assertions and zero failures. Example responses are illustrative.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | / | Check API availability |
| POST | /login | Exchange email and password for a two-hour JWT |
| GET | /users | List assignee IDs and names |
| GET | /tasks | List all tasks |
| POST | /tasks | Create a task |
| PUT | /tasks/{task_id} | Replace editable fields |
| PATCH | /tasks/{task_id}/status | Update status only |
| DELETE | /tasks/{task_id} | Delete a task |

All user and task requests require `Authorization: Bearer <token>`. Each task references one user through `tasks.assignee_id`. A user may have any number of tasks.

![Taskora database diagram](docs/Taskora-ERD.png)

## Taskora AI Assistant

Taskora integrates an AI-powered chatbot that allows users to retrieve task information using natural language.

### Technologies

- AI Model: Google Gemini 3.1 Flash-Lite
- Backend: FastAPI
- Database: PostgreSQL
- ORM: SQLAlchemy
- HTTP Client: Python urllib
- Authentication: JWT

### How It Works

1. The user submits a question through the chatbot.
2. FastAPI validates the JWT token.
3. Gemini classifies the question into a supported intent.
4. SQLAlchemy retrieves the relevant task information.
5. The backend formats the response and returns it to the chatbot.

### AI Chatbot Configuration

1. Generate an API key at https://aistudio.google.com/api-keys
2. Add the following variable to backend/.env

```
GEMINI_API_KEY=your_gemini_api_key_here
```

3. Restart the FastAPI backend.
4. Start the frontend and log in.
5. Click the Taskora AI button on the dashboard.

The chatbot requires an internet connection and a valid Gemini API key. Core task management features remain available without Gemini.

### Supported Questions

| Example Question | Intent |
|---|---|
| Tampilkan tugas yang belum selesai | open |
| Berapa tugas yang sudah selesai? | count_done |
| Apa saja deadline hari ini? | today |
| Siapa assignee tugas Design Dashboard? | owner |

### Chatbot API

- Method: POST
- Endpoint: /chat
- Authentication: Bearer JWT
- Request body: {"question":"Berapa tugas yang sudah selesai?"}
- Example response: {"answer":"Kerja bagus! Sudah ada 3 tugas yang selesai. ✨"}

### Privacy and Limitations

- Only the question and classification instructions are sent to Gemini.
- Database records are processed by the backend.
- The chatbot supports read-only task queries.
- Each question is processed independently.
- API keys must remain private and excluded from Git.

## Personal and Team Workspaces

- User registration with password validation
- Automatic personal workspace creation
- Private task management
- Team creation and member invitations
- Accept or reject invitations
- Workspace-based task assignment
- Deadline date and time (WIB)
- Workspace-aware AI assistant

### Workspace Database Setup

For a fresh installation, run the following command after creating the tables and seeding demo users, before starting FastAPI.

    docker exec -i moonlay-db psql -v ON_ERROR_STOP=1 -U moonlay -d task_db < backend/workspace.sql

Use the database name configured in DATABASE_URL if different.

Team invitations are delivered through in-app notifications using registered email addresses.

The X-Workspace-Id request header selects a team workspace. Without this header, the API uses the authenticated user's personal workspace.
