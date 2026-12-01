# Tuesday app

## Run locally

Start the backend in one terminal, from the project root. It reads `DATABASE_URL` from the environment or `.env` and listens on http://127.0.0.1:5050.

```bash
python3 app.py
```

Start the frontend in a second terminal:

```bash
cd frontend && npm install && npm run dev
```

Vite proxies `/api` requests to the Flask app. Open the URL Vite prints.
