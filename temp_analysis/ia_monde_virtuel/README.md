
# Kimham AI — Ready-to-Deploy Monorepo

This repository is a **clean, functional, and deployable** base for your AI + “virtual world” demo.
It includes a Flask web app (`mother_dashboard`) that runs a tiny Universe simulation (`universe`)
and an assistant engine (`mother_ai`).

The repo is structured, documented, tested (smoke-level), and provides **one-click scripts** for local
runs and **Render/Railway/ngrok** deployment notes. All dependencies are declared (with `scikit-learn` instead
of `sklearn`).

> ✅ **Local dev time (first run):** ~5–10 minutes to install dependencies (varies by machine).  
> ✅ **Default local URL:** http://127.0.0.1:6000  
> ✅ **Healthcheck:** `GET /healthz` → `{"status":"ok"}`

---

## 1) Repository structure

```
Kimham_AI_Ready/
├─ mother_dashboard/
│  ├─ __init__.py
│  ├─ app.py
│  ├─ templates/
│  │  └─ index.html
│  └─ static/
│     └─ app.js
├─ universe/
│  ├─ __init__.py
│  └─ universe.py
├─ mother_ai/
│  ├─ __init__.py
│  └─ engine.py
├─ configs/
│  ├─ __init__.py
│  └─ config.yaml
├─ logs/
│  └─ .gitkeep
├─ tests/
│  ├─ __init__.py
│  └─ test_smoke.py
├─ .gitignore
├─ README.md
├─ requirements.txt
├─ requirements-dev.txt
├─ start_all.sh
├─ start_all.ps1
├─ render.yaml
├─ Procfile
└─ Makefile
```

- All importable directories contain `__init__.py`.
- The app reads the port from `PORT` env var (default **6000**).

---

## 2) Installation

**Prérequis : Python 3.9+ recommandé**

### Linux / macOS

```bash
git clone <your-repo-url>.git
cd Kimham_AI_Ready

# Create venv + install deps
python -m venv venv
source venv/bin/activate
pip install -U pip wheel
pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
git clone <your-repo-url>.git
cd Kimham_AI_Ready

python -m venv venv
venv\Scripts\Activate
python -m pip install -U pip wheel
pip install -r requirements.txt
```

---

## 3) Running locally

```bash
# from repo root
export PYTHONPATH=.
python mother_dashboard/app.py
# -> http://127.0.0.1:6000
```

or

```bash
bash start_all.sh
```

On Windows PowerShell:

```powershell
./start_all.ps1
```

---

## 4) Quick tests & checks

We run three checks:

1. Shell script syntax:
   ```bash
   bash -n start_all.sh
   ```

2. Dependencies resolve (no install here, install step is above):
   ```bash
   pip install -r requirements.txt
   ```

3. Python path/imports are OK:
   ```bash
   PYTHONPATH=. python -m compileall .
   # Optionally import the app without launching the server:
   PYTHONPATH=. python -c "import mother_dashboard.app as _; print('app_import_ok')"
   ```

Smoke tests:
```bash
pytest -q
```

---

## 5) Deployment

### Render.com

- File: **render.yaml**
- Render will run:
  - Build: `pip install -r requirements.txt`
  - Start: `gunicorn -w 2 -k gthread -b 0.0.0.0:$PORT mother_dashboard.app:app`

Steps:

1. Push this repo to GitHub.
2. On Render, **New +** → **Web Service** → connect repo.
3. Select runtime **Python**.
4. Render detects `render.yaml`. Confirm the plan and deploy.
5. After deploy, open the URL Render provides (e.g. `https://your-app.onrender.com`).

### Railway.app

- Add a new project from GitHub.
- Set a service with:
  - Start command: `gunicorn -w 2 -k gthread -b 0.0.0.0:$PORT mother_dashboard.app:app`
  - Variable `PORT` will be injected automatically by Railway.

### ngrok (for private/local URL)

```bash
# in one terminal
PYTHONPATH=. python mother_dashboard/app.py

# in another terminal (requires ngrok)
ngrok http 6000
```
ngrok will output a **public https URL** that tunnels to your local app.

---

## 6) Notable implementation details

- **Imports & PYTHONPATH:** We ensure `PYTHONPATH=.` in scripts; `app.py` also appends the parent folder to `sys.path` defensively.
- **No `sklearn`:** requirements use **`scikit-learn`** (correct package name) and **`pyyaml`** for YAML configs.
- **Gunicorn-ready:** Production servers should not use the Flask dev server. Use **gunicorn** for Render/Railway.
- **Port binding:** `app.py` reads `PORT` (default 6000) and binds to `0.0.0.0`.

---

## 7) API (selected)

- `GET /` → UI
- `GET /healthz` → `{"status":"ok"}`
- `GET /api/agents` → list of agents (truncated snapshot)
- `GET /api/agent/<marker>` → full detail snapshot
- `POST /api/modify_agent` → body: `{"marker":"...", "updates": { "cooperativeness":0.8 }}`
- `POST /chat` → body: `{"message":"list agents"}`

---

## 8) Dev quality

- Docstrings & comments included.
- `requirements-dev.txt` for lint/tests (`black`, `flake8`, `pytest`).
- Keep commits **atomic** with meaningful messages. CI-friendly: `pytest` + `python -m compileall .`.

---

## 9) Known-good commands

```bash
bash -n start_all.sh
pip install -r requirements.txt
PYTHONPATH=. python -m compileall .
PYTHONPATH=. python -c "import mother_dashboard.app as _; print('app_import_ok')"
pytest -q
```


---

## 10) Lancer un module legacy depuis l'UI / API

- L’UI (panneau de droite) liste automatiquement les modules `legacy.*` qui exposent une fonction `main(...)`.
- Vous pouvez aussi appeler l’API directement :

```bash
curl -X POST $BASE_URL/legacy/run   -H "Content-Type: application/json"   -d '{"module":"legacy.chemin.vers.module","callable":"main","args":[],"kwargs":{}}'
```
