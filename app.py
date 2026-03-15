from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from supabase import create_client, Client
from dotenv import load_dotenv
from datetime import datetime

# ─── Load Environment Variables ───────────────────────────────────────────────
load_dotenv()

# ─── Flask App ────────────────────────────────────────────────────────────────
app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = os.environ.get("SECRET_KEY", "classroom-portal-secret-2024")

CORS(app)

# ─── Supabase Configuration ───────────────────────────────────────────────────
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_ANON_KEY = os.environ.get("SUPABASE_ANON_KEY")

if not SUPABASE_URL or not SUPABASE_ANON_KEY:
    raise RuntimeError("SUPABASE_URL and SUPABASE_ANON_KEY must be set in .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

# ─── Email Configuration ──────────────────────────────────────────────────────
EMAIL_USER = os.environ.get("EMAIL")
EMAIL_PASS = os.environ.get("EMAIL_PASSWORD")


def build_email_html(student_name: str, teacher_name: str, subject: str, message: str) -> str:
    """Build a beautiful HTML email for announcements."""
    now = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{subject}</title>
</head>
<body style="margin:0;padding:0;background:#f0f4f8;font-family:'Segoe UI',Helvetica,Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f0f4f8;padding:40px 0;">
    <tr><td align="center">
      <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;">

        <!-- Header -->
        <tr><td style="background:linear-gradient(135deg,#1a1f36 0%,#2d3561 100%);border-radius:16px 16px 0 0;padding:36px 40px;">
          <table width="100%" cellpadding="0" cellspacing="0">
            <tr>
              <td>
                <div style="display:inline-block;background:rgba(255,255,255,0.12);border-radius:10px;padding:8px 16px;margin-bottom:16px;">
                  <span style="color:#a5b4fc;font-size:11px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;">📢 Class Announcement</span>
                </div>
                <h1 style="color:#ffffff;margin:0;font-size:24px;font-weight:700;line-height:1.3;">{subject}</h1>
                <p style="color:#a5b4fc;margin:8px 0 0;font-size:13px;">From: <strong style="color:#c7d2fe;">{teacher_name}</strong></p>
              </td>
              <td align="right" style="vertical-align:top;">
                <div style="width:52px;height:52px;background:rgba(255,255,255,0.15);border-radius:50%;text-align:center;line-height:52px;font-size:22px;">🎓</div>
              </td>
            </tr>
          </table>
        </td></tr>

        <!-- Body -->
        <tr><td style="background:#ffffff;padding:36px 40px;">
          <p style="color:#374151;font-size:16px;margin:0 0 20px;">Dear <strong style="color:#1a1f36;">{student_name}</strong>,</p>
          <div style="background:#f8faff;border-left:4px solid #4f46e5;border-radius:0 10px 10px 0;padding:20px 24px;margin-bottom:24px;">
            <p style="color:#374151;font-size:15px;line-height:1.7;margin:0;white-space:pre-wrap;">{message}</p>
          </div>
          <p style="color:#6b7280;font-size:13px;margin:0;">Please acknowledge this announcement or reach out to your teacher if you have any questions.</p>
        </td></tr>

        <!-- Footer -->
        <tr><td style="background:#f8faff;border-radius:0 0 16px 16px;padding:20px 40px;border-top:1px solid #e5e7eb;">
          <table width="100%" cellpadding="0" cellspacing="0">
            <tr>
              <td><p style="color:#9ca3af;font-size:12px;margin:0;">Sent on {now}</p></td>
              <td align="right"><p style="color:#9ca3af;font-size:12px;margin:0;">ClassRoom Portal 🎓</p></td>
            </tr>
          </table>
        </td></tr>

      </table>
    </td></tr>
  </table>
</body>
</html>"""


def send_email(to: str, subject: str, html_body: str, text_body: str):
    """Send HTML email via Gmail SMTP."""
    if not EMAIL_USER or not EMAIL_PASS:
        raise Exception("Email credentials not configured. Set EMAIL and EMAIL_PASSWORD in .env")

    msg = MIMEMultipart("alternative")
    msg["From"] = f"ClassRoom Portal <{EMAIL_USER}>"
    msg["To"] = to
    msg["Subject"] = subject

    msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.sendmail(EMAIL_USER, to, msg.as_string())


# ─── Auth Helpers ─────────────────────────────────────────────────────────────
def get_token():
    auth = request.headers.get("Authorization", "")
    return auth.replace("Bearer ", "").strip()


def get_client_with_token(token: str) -> Client:
    from supabase.client import ClientOptions
    return create_client(
        SUPABASE_URL,
        SUPABASE_ANON_KEY,
        options=ClientOptions(headers={"Authorization": f"Bearer {token}"})
    )


# ─── Main Page ────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


# ─── Authentication API ───────────────────────────────────────────────────────
@app.route("/api/auth/signup", methods=["POST"])
def signup():
    data = request.get_json() or {}
    email = data.get("email", "").strip()
    password = data.get("password", "")
    full_name = data.get("full_name", "").strip()
    department = data.get("department", "").strip()

    if not all([email, password, full_name]):
        return jsonify({"error": "All fields required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    try:
        res = supabase.auth.sign_up({"email": email, "password": password})

        if res.user:
            supabase.table("mentors").insert({
                "id": res.user.id,
                "email": email,
                "full_name": full_name,
                "department": department or "General"
            }).execute()

            return jsonify({
                "user": {"id": res.user.id, "email": email},
                "access_token": res.session.access_token if res.session else None,
                "full_name": full_name,
                "department": department or "General"
            })

        return jsonify({"error": "Signup failed"}), 400

    except Exception as e:
        err = str(e)
        if "already registered" in err.lower():
            return jsonify({"error": "Email already registered. Please sign in."}), 400
        return jsonify({"error": err}), 400


@app.route("/api/auth/signin", methods=["POST"])
def signin():
    data = request.get_json() or {}
    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    try:
        res = supabase.auth.sign_in_with_password({"email": email, "password": password})

        if res.user and res.session:
            mentor = supabase.table("mentors") \
                .select("*") \
                .eq("id", res.user.id) \
                .maybe_single() \
                .execute()

            return jsonify({
                "user": {"id": res.user.id, "email": res.user.email},
                "access_token": res.session.access_token,
                "full_name": mentor.data.get("full_name", email) if mentor.data else email,
                "department": mentor.data.get("department", "General") if mentor.data else "General"
            })

        return jsonify({"error": "Invalid credentials"}), 401

    except Exception as e:
        return jsonify({"error": "Invalid email or password"}), 401


# ─── Students API ─────────────────────────────────────────────────────────────
@app.route("/api/students", methods=["GET"])
def get_students():
    token = get_token()
    try:
        client = get_client_with_token(token)
        res = client.table("students") \
            .select("*") \
            .order("created_at", desc=True) \
            .execute()
        return jsonify(res.data or [])
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/students", methods=["POST"])
def add_student():
    token = get_token()
    data = request.get_json() or {}

    # Validate required fields
    required = ["student_name", "register_number", "phone_number", "email",
                "date_of_birth", "blood_group", "address",
                "parent_name", "parent_occupation", "parent_phone"]
    missing = [f for f in required if not str(data.get(f) or "").strip()]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    try:
        client = get_client_with_token(token)
        user = client.auth.get_user(token)
        data["mentor_id"] = user.user.id
        data["cgpa"] = float(data.get("cgpa") or 0)
        data["gpa"] = float(data.get("gpa") or 0)
        # Remove any extra fields
        allowed = required + ["cgpa", "gpa", "arrears_details", "scholarship_details",
                              "hackathon_details", "siblings_details", "mentor_id"]
        clean = {k: v for k, v in data.items() if k in allowed}
        res = client.table("students").insert(clean).execute()
        return jsonify(res.data[0]), 201
    except Exception as e:
        err = str(e)
        if "duplicate" in err.lower() or "unique" in err.lower():
            return jsonify({"error": "Register number already exists"}), 400
        return jsonify({"error": err}), 400


@app.route("/api/students/<student_id>", methods=["PUT"])
def update_student(student_id):
    token = get_token()
    data = request.get_json() or {}

    try:
        client = get_client_with_token(token)
        data["cgpa"] = float(data.get("cgpa") or 0)
        data["gpa"] = float(data.get("gpa") or 0)
        # Remove mentor_id from updates
        data.pop("mentor_id", None)
        data.pop("id", None)

        res = client.table("students") \
            .update(data) \
            .eq("id", student_id) \
            .execute()

        if not res.data:
            return jsonify({"error": "Student not found or unauthorized"}), 404

        return jsonify(res.data[0])
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/students/<student_id>", methods=["DELETE"])
def delete_student(student_id):
    token = get_token()
    try:
        client = get_client_with_token(token)
        client.table("students") \
            .delete() \
            .eq("id", student_id) \
            .execute()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ─── Stats API ────────────────────────────────────────────────────────────────
@app.route("/api/stats")
def stats():
    token = get_token()
    try:
        client = get_client_with_token(token)
        res = client.table("students").select("*").execute()
        students = res.data or []

        cgpa_values = [float(s.get("cgpa") or 0) for s in students]
        avg_cgpa = round(sum(cgpa_values) / len(cgpa_values), 2) if cgpa_values else 0

        return jsonify({
            "totalStudents": len(students),
            "studentsWithArrears": len([s for s in students if (s.get("arrears_details") or "").strip()]),
            "lowCGPAStudents": len([s for s in students if float(s.get("cgpa") or 0) < 7]),
            "scholarshipStudents": len([s for s in students if (s.get("scholarship_details") or "").strip()]),
            "avgCGPA": avg_cgpa,
            "hackathonStudents": len([s for s in students if (s.get("hackathon_details") or "").strip()])
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ─── Announcements API ────────────────────────────────────────────────────────
@app.route("/api/announcement", methods=["POST"])
def send_announcement():
    token = get_token()
    data = request.get_json() or {}

    subject = data.get("subject", "").strip() or "Class Announcement"
    message = data.get("message", "").strip()
    target = data.get("target", "all")  # "all", "arrears", "low_cgpa"

    if not message:
        return jsonify({"error": "Message is required"}), 400

    try:
        client = get_client_with_token(token)

        # Get teacher info
        user = client.auth.get_user(token)
        mentor = client.table("mentors").select("full_name").eq("id", user.user.id).maybe_single().execute()
        teacher_name = mentor.data.get("full_name", "Your Teacher") if mentor.data else "Your Teacher"

        # Get students based on target
        res = client.table("students").select("email, student_name, arrears_details, cgpa").execute()
        all_students = res.data or []

        if target == "arrears":
            students = [s for s in all_students if (s.get("arrears_details") or "").strip()]
        elif target == "low_cgpa":
            students = [s for s in all_students if float(s.get("cgpa") or 0) < 7.0]
        else:
            students = all_students

        if not students:
            return jsonify({"error": "No students match the selected filter", "sent": 0, "total": 0}), 200

        # Save announcement to DB
        try:
            client.table("announcements").insert({
                "mentor_id": user.user.id,
                "subject": subject,
                "message": message,
                "target": target,
                "recipients_count": len(students)
            }).execute()
        except Exception:
            pass  # Table may not exist yet

        sent = 0
        errors = []

        for student in students:
            try:
                html_body = build_email_html(
                    student_name=student["student_name"],
                    teacher_name=teacher_name,
                    subject=subject,
                    message=message
                )
                text_body = f"Dear {student['student_name']},\n\n{message}\n\n— {teacher_name}"

                send_email(
                    to=student["email"],
                    subject=subject,
                    html_body=html_body,
                    text_body=text_body
                )
                sent += 1
            except Exception as e:
                errors.append(f"{student['student_name']}: {str(e)}")

        return jsonify({
            "sent": sent,
            "total": len(students),
            "errors": errors,
            "teacher": teacher_name
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/announcements", methods=["GET"])
def get_announcements():
    token = get_token()
    try:
        client = get_client_with_token(token)
        user = client.auth.get_user(token)
        try:
            res = client.table("announcements") \
                .select("*") \
                .eq("mentor_id", user.user.id) \
                .order("created_at", desc=True) \
                .limit(20) \
                .execute()
            return jsonify(res.data or [])
        except Exception:
            return jsonify([])
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ─── Health Check ─────────────────────────────────────────────────────────────
@app.route("/health")
def health():
    return jsonify({"status": "ok", "version": "2.0.0"})


# ─── Run App ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_ENV") == "development")
