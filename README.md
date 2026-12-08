
## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Add real API keys to `.env` only if you want live provider calls. Never commit `.env`.
The application and tests can be demonstrated without keys using mock mode.

## Task 1 – SDK calls, streaming and cost
```bash
python -m task1.demo
uvicorn task1.main:app --reload
curl -N -X POST http://127.0.0.1:8000/chat/stream -H "Content-Type: application/json" -d '{"prompt":"Explain Python in one sentence"}'
curl http://127.0.0.1:8000/usage
```
Without `OPENAI_API_KEY`, Task 1 uses an explicitly labelled mock response. With a key, official SDK calls are used. The Anthropic call similarly requires `ANTHROPIC_API_KEY`.

## Task 2 – Retries and async
```bash
python -m task2.demo
pytest -q task2
```
The retry demonstration uses mock HTTP errors so it is deterministic and costs nothing. AsyncOpenAI uses the real SDK when a key is configured; otherwise a mock async client is used.

Exponential backoff increases the delay after each failed attempt (for example, 1s then 2s).
Jitter adds a small random amount to the delay.
This prevents many clients retrying at exactly the same moment.
The demo sets a short wait for fast local verification; the production retry decorator uses exponential backoff.

## Task 3 – Tools and conversation memory
```bash
python -m task3.demo
pytest -q task3
```
Three local tools are defined with JSON schemas. The reusable loop accepts model tool calls and returns every result with its `tool_call_id`. The demo simulates the model so it can run offline.

## Task 4 – Secured FastAPI backend
```bash
uvicorn task4.main:app --reload --port 8001
```
Example:
```bash
curl -X POST http://127.0.0.1:8001/sessions -H "x-api-key: change-this-demo-key"
curl -X POST http://127.0.0.1:8001/sessions/SESSION_ID/chat -H "x-api-key: change-this-demo-key" -H "Content-Type: application/json" -d '{"message":"Hello"}'
curl http://127.0.0.1:8001/sessions/SESSION_ID/messages -H "x-api-key: change-this-demo-key"
```
Replace `SESSION_ID` with the ID returned by the first request. `/health` is public.

## Run all tests and coverage
```bash
pytest -q --cov=task1 --cov=task2 --cov=task3 --cov=task4 --cov-report=term-missing
```
Coverage is an observed result, not a promise. The tests use mocks and do not prove that external provider credentials/network access work.

## GitHub – commit each task separately
```bash
git init
git add requirements.txt .env.example .gitignore README.md
git commit -m "chore: add Week 5 project setup"

git add task1
git commit -m "feat(task-1): add SDK streaming and usage tracking"

git add task2
git commit -m "feat(task-2): add retries and async LLM calls"

git add task3
git commit -m "feat(task-3): add tools and conversation memory"

git add task4 tests
git commit -m "feat(task-4): add secured FastAPI backend and tests"
```
Connect an existing empty GitHub repository:
```bash
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git branch -M main
git push -u origin main
```
If `origin` already exists, inspect it with `git remote -v` and update it with:
`git remote set-url origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git`

Before pushing, run `git status` and confirm `.env` is not listed. `.gitignore` excludes it. If a secret was ever committed, rotate/revoke it; deleting the file in a later commit does not remove it from Git history.
