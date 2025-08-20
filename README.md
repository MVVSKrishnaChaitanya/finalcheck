# Question Paper Generator (Python + Vercel)

A minimal, **Python-based** question paper generator with a static UI and a Flask API, deployable on **Vercel**.

## What’s inside?

- `index.html` — static single-page UI
- `api/index.py` — Flask app (WSGI) exposed as a Vercel Function
- `requirements.txt` — Python dependencies

## Run locally (optional)

```bash
# Use Vercel CLI for a local dev server that mirrors production
npm i -g vercel
vercel dev
# open http://localhost:3000
```

## Deploy to Vercel

1. Create a **GitHub** repo and push the files (see commands below).
2. Go to **Vercel** → “Add New…” → “Project”, import your GitHub repo.
3. **No build command** is needed. Leave defaults.
4. Deploy. Your site will serve:
   - Static UI at `/`
   - Python API at `/api/index`

> The Python Runtime on Vercel detects `.py` files under `api/` with an exported `app` (WSGI/ASGI) or `handler`. Dependencies from `requirements.txt` are auto-installed.

## Push to GitHub

```bash
git init
git add .
git commit -m "feat: question paper generator (Python + Vercel)"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

## API

`POST /api/index`

```json
{
  "syllabus": "Unit I: ...\nUnit II: ...",
  "counts": {"mcq": 5, "short": 5, "long": 3},
  "meta": {"title": "Midterm", "time_hours": "3", "max_marks": 100},
  "difficulty": "balanced",
  "seed": 42
}
```

**Response**

```json
{ "ok": true, "text": "rendered question paper...", "counts": { ... } }
```

## Notes

- Replace placeholder answers with your own keys/model answers.
- Tweak generation logic inside `api/index.py` to align with your syllabus & marking scheme.
