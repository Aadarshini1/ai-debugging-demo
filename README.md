# AI Debugging Assistant

A Flask-based AI coding assistant with user authentication, code debugging, explanation, completion, simulated output, chat history, and feedback.

## Features
- AI-assisted diagnosis and code correction through OpenRouter
- Lightweight programming-language heuristic (no serialized ML model required)
- Explain, complete, and simulate code through LLM prompts
- Login/register and per-user chat history
- Online code execution is intentionally disabled for safety

## Run locally
1. Install Python 3.11+.
2. Create and activate a virtual environment.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file in the project root:
   ```env
   OPENROUTER_API_KEY=your_openrouter_api_key
   SECRET_KEY=replace_with_a_long_random_secret
   LLM_MODEL=openrouter/free
   ```
5. Start the app:
   ```bash
   python app.py
   ```
6. Open http://127.0.0.1:5000 and register an account.

## Render deployment
This repository includes `render.yaml`. Connect the GitHub repository to Render as a Web Service and set `OPENROUTER_API_KEY` in the service's Environment settings. Render generates `SECRET_KEY` from the blueprint. Build command: `pip install -r requirements.txt`; start command: `gunicorn --timeout 200 app:app`.

**Secrets:** Never commit API keys or production secrets. Use environment variables or the hosting provider's secret settings.

## Notes
- The debug endpoint returns an empty error list and preserves the submitted code when the model reports no clear errors.
- The language classifier is a heuristic only; the LLM performs the error analysis.
- The `/run` endpoint is disabled. User-submitted code is not executed on the server.
