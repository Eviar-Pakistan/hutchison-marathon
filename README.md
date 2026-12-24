# HutchisonPort Walkathon 2026 Registration Portal

Public registration form, unique email codes, and an admin check-in desk.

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

Admin login (from `.env`):

- Username: `admin`
- Password: `WalkathonAdmin2026`

## 3. Frontend

```powershell
cd "d:\Hutch Marathon\frontend"
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). The frontend talks to Django at `http://127.0.0.1:8001` because port 8000 may already be in use.

## 4. Gmail SMTP

Thank-you emails need a Gmail App Password:

1. Google Account → Security → turn on 2-Step Verification
2. Create an App Password
3. Put these in `backend/.env`:

```env
EMAIL_HOST_USER=your-gmail@gmail.com
EMAIL_HOST_PASSWORD=your16charapppassword
DEFAULT_FROM_EMAIL=your-gmail@gmail.com
```

Until Gmail is configured, Django prints the email in the backend terminal.

## API

- `POST /api/register/`
- `POST /api/admin/login/`
- `GET /api/admin/lookup/?code=12345`
- `POST /api/admin/registrations/<id>/welcome-pack/`
- `POST /api/admin/registrations/<id>/proceed/`
