# Database tier (PostgreSQL) — EC2 #3

This runs on a dedicated EC2 instance. Only the **backend** EC2 should be
allowed to connect to it (port `5432`).

## 1. Install PostgreSQL (Ubuntu)

```bash
sudo apt update
sudo apt install -y postgresql postgresql-contrib
sudo systemctl enable --now postgresql
```

## 2. Create the database and an app user

```bash
sudo -u postgres psql <<'SQL'
CREATE DATABASE appdb;
CREATE USER appuser WITH PASSWORD 'change_me_strong_password';
GRANT ALL PRIVILEGES ON DATABASE appdb TO appuser;
SQL
```

## 3. Load the schema

```bash
sudo -u postgres psql -d appdb -f schema.sql
# grant table privileges to the app user
sudo -u postgres psql -d appdb -c "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO appuser;"
sudo -u postgres psql -d appdb -c "GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO appuser;"
```

## 4. Allow remote connections (from the backend EC2 only)

Edit `postgresql.conf` (path e.g. `/etc/postgresql/16/main/postgresql.conf`):

```
listen_addresses = '*'
```

Edit `pg_hba.conf` in the same directory and add a line allowing the
**backend EC2 private IP** (recommended: use the VPC private IP/subnet):

```
# TYPE  DATABASE  USER      ADDRESS                METHOD
host    appdb     appuser   10.0.1.55/32           scram-sha-256
```

Restart:

```bash
sudo systemctl restart postgresql
```

## 5. AWS Security Group

- Inbound rule: **PostgreSQL / TCP 5432**, Source = the **backend EC2's
  security group** (or its private IP). Do **not** open 5432 to `0.0.0.0/0`.
