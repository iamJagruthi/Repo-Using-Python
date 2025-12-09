from flask import Flask, request, jsonify
from flask_restful import Api, Resource
import psycopg2
import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timedelta
import uuid
import re
from app_config import SMTP_EMAIL, SMTP_PASSWORD
from apscheduler.schedulers.background import BackgroundScheduler
from db import get_connection

app = Flask(__name__)
api = Api(app)

# ---------- GET ALL USERS ----------
class GetAllUsers(Resource):
    def get(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, firstname, lastname, email, mobile, gender, status FROM users;")
            rows = cur.fetchall()
            cur.close()
            conn.close()

            users = []
            for row in rows:
                users.append({
                    "id": row[0],
                    "firstname": row[1],
                    "lastname": row[2],
                    "email": row[3],
                    "mobile": row[4],
                    "gender": row[5],
                    "status": row[6]
                })

            return {"users": users}, 200

        except Exception as e:
            return {"error": str(e)}, 500


# ---------- INSERT USER ----------
class InsertUser(Resource):
    def post(self):
        data = request.get_json()

        if not data:
            return {"error": "Invalid or missing JSON body"}, 400

        firstname = data.get("firstname")
        lastname = data.get("lastname")
        email = data.get("email")
        mobile = data.get("mobile")
        password = data.get("password")
        gender = data.get("gender")

        # Email validation
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.(com|in)$'
        if not email or not re.match(email_pattern, email):
            return {"error": "Invalid email. Must contain .com or .in"}, 400

        # Mobile validation
        if not mobile or not re.fullmatch(r"\d{10}", mobile):
            return {"error": "Mobile number must be exactly 10 digits"}, 400

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("SELECT * FROM users WHERE email=%s;", (email,))
            existing_user = cur.fetchone()

            if existing_user:
                return {"message": "User already registered"}, 200

            cur.execute("""
                INSERT INTO users (firstname, lastname, email, mobile, password, gender, status)
                VALUES (%s, %s, %s, %s, %s, %s, 'inactive')
                RETURNING id, firstname, lastname, email, mobile, password, gender, status;
            """, (firstname, lastname, email, mobile, password, gender))

            new_user = cur.fetchone()
            conn.commit()

            if new_user is None:
                return {"error":"Failed to crate user"}, 500

            user_data = {
                "id": new_user[0],
                "firstname": new_user[1],
                "lastname": new_user[2],
                "email": new_user[3],
                "mobile": new_user[4],
                "password": new_user[5],
                "gender": new_user[6],
                "status": new_user[7]
            }

            return {"message": "User created", "user_details": user_data}, 201

        except Exception as e:
            return {"error": str(e)}, 500


# ---------- LOGIN ----------
class LoginAPI(Resource):
    def post(self):
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return {"error": "Email and password required"}, 400

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE email=%s;", (email,))
        user = cur.fetchone()

        if not user:
            return {"error": "User not found"}, 404

        if password != user[5]:
            return {"error": "Incorrect password"}, 401

        session_id = str(uuid.uuid4())

        cur.execute("""
            UPDATE users
            SET status='active', session_id=%s, login_time=NOW()
            WHERE email=%s;
        """, (session_id, email))
        conn.commit()

        firstname = user[1]
        lastname = user[2]

        cur.close()
        conn.close()

        return {
            "message": f"Welcome {firstname} {lastname}",
            "session_id": session_id,
            "status": "active"
        }, 200


# ---------- USER DETAILS (email only) ----------
class UserDetailsAPI(Resource):
    def post(self):
        data = request.get_json()
        email = data.get("email")

        if not email:
            return {"error": "Email is required"}, 400

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE email=%s;", (email,))
        user = cur.fetchone()

        if not user:
            return {"error": "User not found"}, 404

        user_id, fname, lname, email, mobile, password, gender, status, session_id, login_time = user

        if not session_id:
            return {"error": "User is not logged in"}, 400

        now = datetime.now()
        if now - login_time > timedelta(minutes=15):
            cur.execute("UPDATE users SET status='inactive', session_id=NULL WHERE email=%s;", (email,))
            conn.commit()
            send_session_expired_email(email)
            return {"error": "Session expired"}, 400

        return {
            "session_id": session_id,
            "user_details": {
                "id": user_id,
                "firstname": fname,
                "lastname": lname,
                "email": email,
                "mobile": mobile,
                "gender": gender,
                "status": status
            }
        }, 200

class DeleteUserAPI(Resource):
    def delete(self):
        data = request.get_json()
        email = data.get("email")

        if not email:
            return {"error": "Email is required"}, 400

        try:
            conn = get_connection()
            cur = conn.cursor()

            # Check if user exists
            cur.execute("SELECT * FROM users WHERE email = %s;", (email,))
            user = cur.fetchone()

            if not user:
                return {"error": "User not found"}, 404

            # Delete the user
            cur.execute("DELETE FROM users WHERE email = %s;", (email,))
            conn.commit()

            cur.close()
            conn.close()

            return {"message": f"User with email {email} deleted successfully"}, 200

        except Exception as e:
            return {"error": str(e)}, 500


# ---------- LOGOUT ----------
class LogoutAPI(Resource):
    def post(self):
        data = request.get_json()
        email = data.get("email")

        if not email:
            return {"error": "Email required"}, 400

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE users SET status='inactive', session_id=NULL, login_time=NULL
            WHERE email=%s;
        """, (email,))

        conn.commit()
        cur.close()
        conn.close()

        return {"message": "Logged out successfully"}, 200


# ---------- EMAIL SENDING ----------
def send_session_expired_email(email):
    msg = MIMEText("Your session expired after 15 minutes and you have been logged out.")
    msg["Subject"] = "Session Expired"
    msg["From"] = SMTP_EMAIL
    msg["To"] = email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SMTP_EMAIL, SMTP_PASSWORD)
        server.sendmail(SMTP_EMAIL, email, msg.as_string())


# ---------- AUTO LOGOUT ----------
def clean_expired_sessions():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, email FROM users
        WHERE session_id IS NOT NULL AND login_time < NOW() - INTERVAL '1 minutes';
    """)

    expired = cur.fetchall()

    for user_id, email in expired:
        cur.execute("UPDATE users SET status='inactive', session_id=NULL WHERE id=%s;", (user_id,))
        send_session_expired_email(email)
        conn.commit()

    cur.close()
    conn.close()


# Scheduler runs every 5 mins
scheduler = BackgroundScheduler()
scheduler.add_job(clean_expired_sessions, "interval", minutes=5)
scheduler.start()


# ---------- ROUTES ----------
api.add_resource(InsertUser, "/insert_user")
api.add_resource(LoginAPI, "/login")
api.add_resource(LogoutAPI, "/logout")
api.add_resource(GetAllUsers, "/get_users")
api.add_resource(UserDetailsAPI, "/user_details")

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True, port=5000)
