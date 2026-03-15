# 🎓 EduPortal — Classroom Management System

A full-stack teacher portal for managing students, tracking academic performance, and sending email announcements to all students.

---

## ✨ Features

- **Teacher Authentication** — Secure sign-up/sign-in via Supabase Auth
- **Student Management** — Add, edit, view, delete student records
- **Email Announcements** — Send HTML emails to all, arrear, or low-CGPA students
- **Targeted Messaging** — Filter recipients (all / arrear students / low CGPA)
- **Announcement History** — Track every broadcast you've sent
- **Dashboard Analytics** — CGPA distribution, top performers, stats
- **Export CSV** — Download complete student roster
- **Mobile Responsive** — Works on all screen sizes

---

## 🚀 Local Setup

### 1. Clone & Install
```bash
git clone <your-repo>
cd classroom_app
pip install -r requirements.txt
```

### 2. Configure Environment
Edit `.env` with your credentials:
```env
SUPABASE_URL=your-supabase-url
SUPABASE_ANON_KEY=your-anon-key
EMAIL=your-gmail@gmail.com
EMAIL_PASSWORD=your-gmail-app-password   # NOT your Gmail login password
SECRET_KEY=your-random-secret-key
FLASK_ENV=development
```

> ⚠️ **Gmail App Password**: Go to Google Account → Security → 2-Step Verification → App Passwords. Generate one for "Mail".

### 3. Set Up Supabase Database
1. Go to [supabase.com](https://supabase.com) → Your Project → SQL Editor
2. Paste and run the entire contents of `schema.sql`

### 4. Run the App
```bash
python app.py
```
Visit: http://localhost:5000

---

## ☁️ Deploy to Railway (Recommended)

1. Push code to GitHub
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Add environment variables in Railway dashboard (same as `.env`)
4. Railway auto-detects `Procfile` and deploys

---

## ☁️ Deploy to Heroku

```bash
heroku create your-app-name
heroku config:set SUPABASE_URL=... SUPABASE_ANON_KEY=... EMAIL=... EMAIL_PASSWORD=... SECRET_KEY=...
git push heroku main
```

---

## ☁️ Deploy to Render

1. Connect GitHub repo at [render.com](https://render.com)
2. Build Command: `pip install -r requirements.txt`
3. Start Command: `gunicorn app:app --bind 0.0.0.0:$PORT`
4. Add environment variables

---

## 📁 Project Structure
```
classroom_app/
├── app.py              # Flask backend
├── templates/
│   └── index.html      # Full frontend SPA
├── schema.sql          # Supabase DB schema
├── requirements.txt
├── Procfile            # For Heroku/Railway
├── .env                # Local environment (never commit)
└── README.md
```

---

## 🔒 Security Notes

- Never commit `.env` to version control
- Add `.env` to `.gitignore`
- Use environment variables on all hosting platforms
- Gmail App Password is different from your Gmail login password
