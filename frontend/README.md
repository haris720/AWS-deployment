# Frontend tier (React + Vite) — EC2 #1

The UI. It runs in the user's browser and **only** calls the backend API —
it never connects to the database.

## Configure

The backend URL is set via `VITE_API_URL` (see `.env.example`). Vite inlines
it at **build time**, so always rebuild after changing it.

```bash
cd frontend
cp .env.example .env
# edit .env -> VITE_API_URL=http://<backend-ec2-public-ip>:8000
```

## Develop

```bash
npm install
npm run dev            # http://<this-ec2-ip>:5173
```

## Build + serve (production)

```bash
npm install
npm run build          # outputs static files to dist/
```

Serve `dist/` with any static web server. Simplest options:

**Option A — nginx (recommended):**

```bash
sudo apt install -y nginx
sudo cp -r dist/* /var/www/html/
# nginx serves on port 80 by default
```

**Option B — vite preview (quick):**

```bash
npm run preview        # serves dist/ on http://<this-ec2-ip>:4173
```

## AWS Security Group

- Inbound: **TCP 80** (nginx) or **TCP 4173/5173** (preview/dev) from
  `0.0.0.0/0` so users can open the site.
