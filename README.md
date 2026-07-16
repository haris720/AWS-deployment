# 3-Tier Names App (React + Python + PostgreSQL)

A minimal full-stack app built to be deployed on **three separate AWS EC2
instances**, one per tier. The data flow is strictly one direction:

```
  Browser
     │  HTTP (VITE_API_URL)
     ▼
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│  FRONTEND    │ ───▶ │   BACKEND    │ ───▶ │   DATABASE   │
│ React (Vite) │ HTTP │ FastAPI/Py   │ SQL  │ PostgreSQL   │
│   EC2 #1     │      │   EC2 #2     │ 5432 │   EC2 #3     │
└──────────────┘      └──────────────┘      └──────────────┘
```

- The **frontend never touches the database.** It only calls the backend.
- The **backend** is the only tier that connects to PostgreSQL.
- Each tier is a self-contained folder with its own README and config, so
  you can `scp`/clone just that folder onto its EC2 instance.

## Folder layout

| Folder       | Tier     | Deploy to | Key config             |
| ------------ | -------- | --------- | ---------------------- |
| `frontend/`  | React UI | EC2 #1    | `VITE_API_URL`         |
| `backend/`   | Python   | EC2 #2    | `.env` (DB_* + CORS)   |
| `database/`  | Postgres | EC2 #3    | `schema.sql`, pg_hba   |

## Deploy order (recommended)

1. **Database (EC2 #3)** first — see [`database/README.md`](database/README.md).
   Note its **private IP**.
2. **Backend (EC2 #2)** — see [`backend/README.md`](backend/README.md). Set
   `DB_HOST` to the database's private IP and `ALLOWED_ORIGINS` to the
   frontend's URL. Note the backend's **public IP**.
3. **Frontend (EC2 #1)** — see [`frontend/README.md`](frontend/README.md).
   Set `VITE_API_URL` to `http://<backend-public-ip>:8000`, then build.

## Security Groups summary

| Instance | Inbound port | Allowed source                        |
| -------- | ------------ | ------------------------------------- |
| Frontend | 80 (or 5173) | `0.0.0.0/0` (public users)            |
| Backend  | 8000         | Frontend SG / `0.0.0.0/0` if direct   |
| Database | 5432         | **Backend SG only** (never public)    |

> Put all three instances in the **same VPC** and use **private IPs** for
> backend→database traffic. Keep 5432 closed to the public internet.

## Run it all locally first (optional)

```bash
# 1. Postgres (local): create DB + load schema
psql -U postgres -c "CREATE DATABASE appdb;"
psql -U postgres -d appdb -f database/schema.sql

# 2. Backend
cd backend && python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # DB_HOST=localhost
python main.py            # http://localhost:8000

# 3. Frontend (new terminal)
cd frontend && npm install
cp .env.example .env      # VITE_API_URL=http://localhost:8000
npm run dev               # http://localhost:5173
```

Open the frontend, type a name, click **Add**, then click **List**.
