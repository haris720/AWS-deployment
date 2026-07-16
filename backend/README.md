# Backend tier (FastAPI / Python) — EC2 #2

The middle tier. Receives HTTP requests from the frontend and talks to the
PostgreSQL database. **Only this tier connects to the database.**

## Endpoints

| Method | Path          | Purpose                                   |
| ------ | ------------- | ----------------------------------------- |
| GET    | `/health`     | Liveness + DB connectivity check          |
| POST   | `/api/names`  | Save a name  `{ "name": "Alice" }`        |
| GET    | `/api/names`  | List all names (newest first)             |

## Run locally / on EC2

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env      # then edit DB_HOST etc. to point at the DB EC2
python main.py            # serves on 0.0.0.0:8000
```

Quick test:

```bash
curl -X POST http://localhost:8000/api/names -H 'Content-Type: application/json' -d '{"name":"Alice"}'
curl http://localhost:8000/api/names
```

## Run as a service (production)

Create `/etc/systemd/system/backend.service`:

```ini
[Unit]
Description=Names API backend
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/AWS-deployment/backend
EnvironmentFile=/home/ubuntu/AWS-deployment/backend/.env
ExecStart=/home/ubuntu/AWS-deployment/backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now backend
```

## AWS Security Group

- Inbound: **TCP 8000** from the **frontend EC2's security group** (or, if
  users hit the API directly from the browser, from `0.0.0.0/0`).
- Outbound: **TCP 5432** to the **database EC2**.
