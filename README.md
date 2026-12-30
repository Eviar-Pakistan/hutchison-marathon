# Hutchison Ports Walkathon 2027 Registration Portal

Public registration form, unique email codes, admin check-in, and an Ops control panel for reminder emails and certificates.

## Stack

- Frontend: React + Vite
- Backend: Django REST Framework
- Database: AWS RDS MySQL (`hutch_walkathon`)
- Email: Gmail SMTP

## 1. Database

The RDS database `hutch_walkathon` is already created. Connection values live in `backend/.env`.

If you recreate RDS later:

1. Create a MySQL instance with **Standard create**
2. Enable **Public access**
3. Allow inbound **3306** from **My IP**
4. Create the database:

```sql
CREATE DATABASE hutch_walkathon CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## 2. Backend

```powershell
cd "d:\Hutch Marathon\backend"
.\.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py ensure_admin
python manage.py runserver 8001
```

Admin check-in login (from `.env`):

- Username: `admin`
- Password: `WalkathonAdmin2026`

Ops login (`/ops`, from `.env`):

- Username: `ops`
- Password: `admin@123`

## 3. Frontend

```powershell
cd "d:\Hutch Marathon\frontend"
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). The frontend talks to Django at `http://127.0.0.1:8001` because port 8000 may already be in use.

## 4. Namecheap Private Email SMTP

Thank-you emails send from `invites@hutchisonportwalkathon.com`.

1. In Private Email, enable **Connect third-party apps**
2. Create a mailbox application password
3. Put these in `backend/.env`:

```env
EMAIL_HOST=mail.privateemail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=invites@hutchisonportwalkathon.com
EMAIL_HOST_PASSWORD=your-mailbox-app-password
DEFAULT_FROM_EMAIL=invites@hutchisonportwalkathon.com
```

Until the mailbox password is configured, Django prints the email in the backend terminal.

## 5. Ops panel (reminders + certificates)

Open [http://localhost:5173/ops](http://localhost:5173/ops) and sign in with the same admin JWT as `/admin`.

- **Reminders** — queues HTML reminder emails for registrants who have not received one yet
- **Certificates** — queues PDF certificates (from `backend/assets/certificate.png` + VerlagBold) for checked-in participants (`participate=true`) who have not received one yet

Jobs enqueue rows in `email_outbox`. Delivery is **not** done inside the start API.

### Outbox worker (cron)

Run this on a schedule (every minute is enough):

```powershell
cd "d:\Hutch Marathon\backend"
.\.venv\Scripts\activate
python manage.py process_email_outbox --limit 30
```

Windows Task Scheduler example (every 1 minute):

```text
Program: d:\Hutch Marathon\backend\.venv\Scripts\python.exe
Arguments: manage.py process_email_outbox --limit 30
Start in: d:\Hutch Marathon\backend
```

Optional: `--job-id N` to process only one job.

## API

- `POST /api/register/`
- `POST /api/admin/login/`
- `GET /api/admin/lookup/?code=12345`
- `POST /api/admin/registrations/<id>/welcome-pack/`
- `POST /api/admin/registrations/<id>/proceed/`
- `GET /api/ops/summary/`
- `POST /api/ops/reminders/start/`
- `GET /api/ops/reminders/preview/`
- `POST /api/ops/certificates/start/`
- `GET /api/ops/certificates/preview/`
- `GET /api/ops/jobs/<id>/`
- `POST /api/ops/jobs/<id>/retry-failed/`
