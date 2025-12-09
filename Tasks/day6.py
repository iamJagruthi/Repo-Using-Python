from flask import Flask, request, jsonify
from flask_restful import Api, Resource
import psycopg2
import smtplib
from email.mime.text import MIMEText 
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler 
from app_config import SMTP_EMAIL, SMTP_PASSWORD 
import uuid
import re
from db import get_connection

class CreateTable(Resource):
    def post(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
                CREATE TABLE IF NOT EXISTS users(
                    id SERIAL PRIMARY KEY,
                    firstname VARCHAR(59),
                    lastname VARCHAR(50),
                    email VARCHAR(255) UNIQUE NOT NULL,
                    mobile VARCHAR(15),
                    password VARCHAR(100) NOT NULL,
                    gender VARCHAR(10)
                    );
                """)
        
#def status():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("ALTER TABLE users ADD COLUMN session_id VARCHAR(100);")
    conn.commit()
#status()

def timestamps():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("ALTER TABLE users ADD COLUMN login_time TIMESTAMP;")
    conn.commit()
timestamps()

app = Flask(__name__)
api = Api(app)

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

            if not users:
                return {"message": "No users found"}, 404

            return {"users": users}, 200
        
        except Exception as e:
            return {"error": str(e)}, 500


class Insertuser(Resource):
    def post(self):
        data = request.get_json()
        firstname = data.get('firstname')
        lastname = data.get('lastname')
        email = data.get('email')
        mobile = data.get('mobile')
        gender = data.get('gender')
        password = data.get('password')

        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.(com|in)$'

        if not email or not re.match(email_pattern, email):
            return {"error": "Invalid email format should contain .com or .in domain."}
        
        if not mobile or not re.fullmatch(r"\d{10}", mobile):
            return {"error": "Invalid mobile number Must contain exactly 10 numbers."}
        
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("SELECT * FROM users WHERE email = %s;", (email,))
            existing_user = cur.fetchone()

            if existing_user:
                user_data = {
                    "id": existing_user[0],
                    "firstname": existing_user[1],
                    "lastname": existing_user[2],
                    "email": existing_user[3],
                    "mobile": existing_user[4],
                    "password": existing_user[5],
                    "gender": existing_user[6],
                    "status": existing_user[7]
                }
                return {
                    "message": f"Welcome {user_data['firstname']} {user_data['lastname']}, you are already registered with us.",
                    "user_details": user_data
                }, 200

            cur.execute('''
                INSERT INTO users (firstname, lastname, email, mobile, password, gender, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id, firstname, lastname, email, mobile, gender, status
            ''', (firstname, lastname, email, mobile, password, gender, 'inactive'))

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

            cur.close()
            conn.close()
            return {
                "message": f"User {user_data['firstname']} {user_data['lastname']} created successfully.",
                "user_details": user_data
            }, 201

        except Exception as e:
            return {"error": str(e)}, 500
        
class LoginAPI(Resource):
    def post(self):
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return {"error": "please provide both email and password"}, 400
        
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s;", (email,))
        user = cur.fetchone()
    
        if user:
            db_password = user[5]
            if password == db_password:
                firstname = user[1]
                session_id = str(uuid.uuid4())
                cur.execute("UPDATE users SET status = %s, session_id = %s WHERE email = %s;",
                            ('active', session_id, email))
                conn.commit()
                cur.execute("SELECT * FROM users WHERE email = %s;", (email,))
                updated_user = cur.fetchone()

                if updated_user is None:
                   return {"error":"Failed to crate user"}, 500
            
                message = f"Welcome {firstname}!"
                user_data = {
                    "id": updated_user[0],
                    "firstname": updated_user[1],
                    "lastname": updated_user[2],
                    "email": updated_user[3],
                    "mobile": updated_user[4],
                    "password": updated_user[5],
                    "gender": updated_user[6],
                    "status": updated_user[7]
                }
                cur.close()
                conn.close()
                return {
                    "message": message,
                    "session_id": session_id,
                    "user_details": user_data
                }, 200
            else:
                return {"error": "Invalid password"}, 401
        else:
            cur.close()
            conn.close()
            insert_api = Insertuser()
            return insert_api.post()



class LogoutAPI(Resource):
    def post(self):
        data = request.get_json()
        session_id = data.get('session_id')
        email = data.get('email')
        if not session_id or not email:
            return {"error": "please provide both session_id and email"}, 400
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE users SET status = %s, session_id = NUll WHERE email = %s;",
                    ('inactive', email))
        conn.commit()
        cur.close()
        return {"message": "logged out succesfully"},200

def send_session_expired_email(email):
    sender = "your_email@gmail.com"
    password = "your-app-password"

    subject = "Session Expired"
    message = "Your session has expired after 15 minutes. You have been logged out."

    msg = MIMEText(message)
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.sendmail(sender, email, msg.as_string())


def cleaned_expired_sessions():
    conn = get_connection()
    cur =  conn.cursor()

    cur.execute("SELECT id, email, login_time, session_id FROM users WHERE session_id IS NOT NULL AND login_time < NOW()- INTERVAL '15 minutes';")
    expired_users = cur.fetchall()

    for users_id, email in expired_users:
        cur.execute("UPDATE users SET status = 'inactive', session_id = NULL WHERE id = %s;", (users_id,))
        send_session_expired_email(email)
        conn.commit()

class ValidateApi(Resource):
    def post(self):
        data = request.get_json()
        session_id = data.get('session_id')

        if not session_id:
            return {"error": "session_id is required"}, 400

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, email, login_time FROM users WHERE session_id = %s;", (session_id,))
        user = cur.fetchone()

        if not user:
            return {"error": "Invalid or expired session_id"}, 404

        user_id, email, login_time = user
        now = datetime.now()

        if now - login_time < timedelta(minutes=15):
            return {"message": "Session is active"}, 200

        cur.execute("UPDATE users SET status = 'inactive', session_id = NULL WHERE session_id = %s;", (session_id,))
        conn.commit()
        send_session_expired_email(email)

        return {"error": "Session has expired. Please log in again"}, 400

scheduler = BackgroundScheduler()
scheduler.add_job(cleaned_expired_sessions, 'interval', minutes = 15)
scheduler.start()

api.add_resource(Insertuser, '/insert_user')
api.add_resource(LoginAPI, '/login')
api.add_resource(LogoutAPI, '/logout')
api.add_resource(GetAllUsers, '/get_users')

if __name__ == '__main__':
    app.run(debug=True, port = 5000)
