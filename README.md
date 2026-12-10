# InterviewForge

AI-powered mock interview platform converted from the original React + Express + PostgreSQL project to **React + FastAPI + PostgreSQL**.

## Features
- Register and log in using JWT authentication; Argon2 password hashes (existing bcrypt hashes are accepted and upgraded on login).
- Upload a text-based PDF resume and extract its content.
- Select a role and interview difficulty; generate personalized questions using Gemini.
- Answer by typing or speaking (AssemblyAI); listen to AI interviewer audio (Murf, optional).
- Submit code in Monaco Editor for AI review (code is evaluated, not executed).
- Receive structured scores, feedback, and improvement suggestions.
- Review, resume, and delete your own interview history.

## Architecture

React/Vite → Axios → FastAPI routes → Pydantic validation → service layer → SQLAlchemy ORM → PostgreSQL.
Gemini, AssemblyAI and Murf requests originate on the backend.

```text
interview-forge/
  frontend/
    src/
      components/
      pages/
      context/
      services/
      constants/
  backend/
    app/
      core/             # configuration, JWT, password hashing
      database/         # engine and session dependency
      models/           # PostgreSQL-compatible entities
      schemas/          # HTTP and AI response validation
      routes/           # authentication, resume, interview, history
      services/         # AI providers and interview workflow
      repositories/     # database access, optimistic locking
      dependencies/     # dependency injection and authorization
      main.py           # application and error handlers
    alembic/            # versioned database schema
    requirements.txt
    .env.example
  README.md
```

## 1. PostgreSQL setup

Install PostgreSQL and create an empty database using pgAdmin or psql:

```sql
CREATE DATABASE interview_forge;
```

## 2. Backend setup (Windows PowerShell)

Open a terminal in the project folder:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

For macOS/Linux use `python3 -m venv .venv`, `source .venv/bin/activate` and `cp .env.example .env`.

Update the backend .env file:

```dotenv
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/interview_forge
JWT_SECRET=replace-with-your-random-secret
JWT_EXPIRY_MINUTES=10080
CLIENT_URL=http://localhost:5173
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.5-flash
ASSEMBLYAI_API_KEY=
MURF_API_KEY=
```

Generate a strong JWT secret with `python -c "import secrets; print(secrets.token_hex(32))"`.
Use your real PostgreSQL password (percent-encode reserved URL characters), and keep API keys private. Neon URLs with sslmode=require are supported. Gemini is required for interview generation/evaluation. AssemblyAI is required for voice transcription; Murf is optional for spoken interviewer audio. Typed answers work without either voice provider.

From backend:

```powershell
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

- Swagger UI: http://localhost:8000/docs
- API health: http://localhost:8000/api/health
- ReDoc: http://localhost:8000/redoc

## 3. Frontend setup

Open a separate terminal in the project folder:

```powershell
cd frontend
Copy-Item .env.example .env
npm ci
npm run dev
```

Open http://localhost:5173. The frontend uses VITE_API_URL=http://localhost:8000/api by default.

For deployment, set `VITE_API_URL=https://your-backend.example.com/api` on the frontend and
`CLIENT_URL=https://your-frontend.example.com` on the backend. Separate multiple allowed frontend
origins with commas.

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/auth/register | Register |
| POST | /api/auth/login | Log in |
| GET | /api/auth/me | Current profile |
| POST | /api/auth/logout | Client-side logout |
| POST | /api/resume/upload | Upload PDF (multipart field resume) |
| GET | /api/resume/ | Saved resume |
| POST | /api/interview/start | Start interview |
| GET | /api/interview/{id} | Retrieve interview |
| POST | /api/interview/{id}/answer | Submit typed answer |
| POST | /api/interview/transcribe | Transcribe audio (multipart field audio) |
| POST | /api/interview/{id}/answer-audio | Transcribe and submit |
| POST | /api/interview/{id}/code | Evaluate code |
| POST | /api/interview/{id}/end | Generate feedback |
| POST | /api/interview/{id}/speak | Generate base64 audio |
| GET | /api/history/ | Paginated history |
| GET/DELETE | /api/history/{id} | Read/delete interview |
| DELETE | /api/history/clear | Clear own history |

Protected routes require Authorization: Bearer <token>. JSON responses retain the original success/data envelope and camel-case fields for the existing React client.

## Migrating the original database

The model retains the original UUID keys, quoted column names and JSONB data shape. New installations should use Alembic. If reusing the original PERN database, back it up first, compare its schema to legacy-pern-schema.sql and the ORM models, then stamp a verified compatible database with `alembic stamp 0001`. Do not downgrade or reset a database containing your data. Existing JWT sessions will need to sign in again, but compatible password hashes are supported.

## Production considerations

Serve over HTTPS, use a restricted CORS origin and strong secrets. The inherited React client stores access tokens in localStorage; for a more hardened deployment consider short-lived tokens with secure HttpOnly refresh cookies and rate limiting. Add request limits at the reverse proxy. Provider credentials and PostgreSQL connection details belong only on the server.

## Validation performed

The React production build passed. FastAPI routes passed integration checks using an in-memory SQLite database and mocked AI providers (registration, login, PDF upload and replacement, interview progression, code evaluation, feedback, authorization and history). PostgreSQL migration SQL was generated successfully. A live PostgreSQL instance could not be launched in the restricted build environment; real database and AI-provider connections must be verified with your own credentials.
