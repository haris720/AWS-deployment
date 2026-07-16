# AWS Three-Tier Web Application Deployment

A production-style **Three-Tier Web Application** deployed on **Amazon Web Services (AWS)** using separate EC2 instances for the frontend, backend, and database.

The project demonstrates cloud deployment, network isolation, secure communication, reverse proxying, SSL/TLS encryption, and PostgreSQL database integration.

---

# Architecture

```
                                    Internet
                                        │
                                        │
                              https://thexyz.online
                                        │
                                        ▼
                          ┌────────────────────────┐
                          │     GoDaddy DNS        │
                          │   A Record → EC2 IP    │
                          └────────────┬───────────┘
                                       │
                                       ▼
                        ┌────────────────────────────────┐
                        │ Frontend EC2 (Ubuntu 24.04)    │
                        │                                │
                        │  Nginx                         │
                        │  React (Vite)                  │
                        │  Let's Encrypt SSL             │
                        └─────────────┬──────────────────┘
                                      │
                     HTTPS            │          Private VPC
                Static Website        │
                                      ▼
                     Reverse Proxy (/api, /health)
                                      │
                                      ▼
                    ┌─────────────────────────────────┐
                    │ Backend EC2 (Ubuntu 24.04)      │
                    │                                 │
                    │ FastAPI                         │
                    │ Uvicorn                         │
                    │ Python                          │
                    └──────────────┬──────────────────┘
                                   │
                      PostgreSQL TCP│5432
                                   ▼
                ┌────────────────────────────────────┐
                │ Database EC2 (Ubuntu 24.04)        │
                │ PostgreSQL 18                      │
                │ appdb                              │
                └────────────────────────────────────┘
```

---

# Technology Stack

| Layer | Technology |
|---------|------------|
| Frontend | React + Vite |
| Reverse Proxy | Nginx |
| Backend | FastAPI |
| Application Server | Uvicorn |
| Database | PostgreSQL 18 |
| Operating System | Ubuntu Server 24.04 |
| Cloud | Amazon EC2 |
| DNS | GoDaddy |
| SSL | Let's Encrypt (Certbot) |

---

# Infrastructure

Three EC2 instances were created inside the same AWS VPC.

| Server | Purpose |
|----------|---------|
| Frontend EC2 | React application + Nginx |
| Backend EC2 | FastAPI REST API |
| Database EC2 | PostgreSQL |

Communication between Backend and Database occurs only through **private IP addresses** inside the VPC.

The database is never exposed to the public Internet.

---

# Request Flow

```
Browser
   │
   ▼
https://thexyz.online
   │
   ▼
Nginx
   │
   ├────────────► React Static Files
   │
   └────────────► /api/*
                     │
                     ▼
                 FastAPI
                     │
                     ▼
                PostgreSQL
```

---

# Deployment Workflow

## Step 1

Deploy PostgreSQL on Database EC2.

- Install PostgreSQL
- Create database
- Create application user
- Configure authentication
- Load schema

---

## Step 2

Deploy Backend.

- Install Python
- Create virtual environment
- Install dependencies
- Configure environment variables
- Connect to PostgreSQL
- Create Systemd service
- Expose FastAPI on port 8000

---

## Step 3

Deploy Frontend.

- Build React application
- Install Nginx
- Copy production build
- Configure reverse proxy
- Configure domain
- Configure SSL
- Enable HTTPS

---

# Network Architecture

```
Internet
      │
      ▼
 Port 443
      │
      ▼
Frontend EC2
      │
      │ HTTP (Private)
      ▼
Backend EC2
      │
      │ PostgreSQL
      ▼
Database EC2
```

---

# Security

## Security Groups

### Frontend

Allowed inbound

```
80
443
22 (Administrator IP only)
```

### Backend

Allowed inbound

```
8000
Source:
Frontend Security Group
```

SSH is restricted to the administrator's public IP.

### Database

Allowed inbound

```
5432
Source:
Backend Security Group
```

The database cannot be accessed from the Internet.

---

# Database Security

The PostgreSQL server is configured with

```
listen_addresses
```

allowing only the private network.

Authentication is controlled using

```
pg_hba.conf
```

which allows only the backend server.

Example

```
host appdb appuser 10.0.2.220/32 scram-sha-256
```

Passwords are never hardcoded inside the application.

---

# SSL/TLS

HTTPS is implemented using

- Let's Encrypt
- Certbot
- Nginx

Certificate generation

```
sudo certbot --nginx \
-d thexyz.online \
-d www.thexyz.online
```

Certificates are automatically renewed using Certbot's systemd timer.

---

# HTTP → HTTPS Redirection

Nginx permanently redirects all HTTP requests.

```
http://thexyz.online
```

↓

```
301 Moved Permanently
```

↓

```
https://thexyz.online
```

This ensures all traffic is encrypted.

---

# Reverse Proxy

Nginx serves two purposes.

## Static Files

```
/
```

serves the React application.

## API

```
/api/*
```

is proxied internally to

```
http://10.0.2.220:8000
```

The backend is never directly exposed to users.

---

# Environment Variables

## Frontend

```
VITE_API_URL=https://thexyz.online
```

---

## Backend

```
DB_HOST=10.0.3.100
DB_PORT=5432
DB_NAME=appdb
DB_USER=appuser
DB_PASSWORD=********
ALLOWED_ORIGINS=https://thexyz.online
```

---

# Security Features

- HTTPS encryption
- TLS certificates
- Reverse proxy
- Private VPC communication
- Security Groups
- PostgreSQL authentication
- Private database subnet communication
- CORS protection
- Environment variables for secrets
- Systemd service management

---

# Ports

| Port | Service |
|--------|----------|
| 80 | HTTP |
| 443 | HTTPS |
| 8000 | FastAPI |
| 5432 | PostgreSQL |
| 22 | SSH |

---

# AWS Services Used

- Amazon EC2
- Amazon VPC
- Security Groups
- Internet Gateway
- Route Tables
- Public IPv4 Address

External Services

- GoDaddy DNS
- Let's Encrypt
- Certbot

---

# High-Level Deployment Diagram

```
                  GoDaddy DNS
                       │
                       ▼
                Public IP Address
                       │
                 Port 80 / 443
                       │
                       ▼
                  Frontend EC2
                  ─────────────
                 React + Nginx
                       │
             Reverse Proxy (/api)
                       │
                       ▼
                  Backend EC2
                FastAPI + Uvicorn
                       │
             PostgreSQL Connection
                       │
                       ▼
                 Database EC2
                  PostgreSQL 18
```

---

# Repository Structure

```
AWS-deployment/

│
├── frontend/
│      React + Vite
│
├── backend/
│      FastAPI
│
├── database/
│      PostgreSQL schema
│
└── README.md
```

---

# Future Improvements

- Application Load Balancer (ALB)
- Auto Scaling Group
- Amazon RDS
- AWS Certificate Manager (ACM)
- Route 53
- Docker
- Kubernetes (Amazon EKS)
- CI/CD using GitHub Actions
- Infrastructure as Code using Terraform
- Monitoring using CloudWatch
- AWS WAF
- AWS Secrets Manager

---

# License

MIT License