from flask import Flask, request, jsonify
from flask_restful import Api, Resource
from db import get_connection
import psycopg2
import uuid


#creating table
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
        conn.commit()

CreateTable()
app = Flask(__name__)
api = Api(app)

class Insertuser(Resource):
    def post(self):
        data = request.get_json()
        firstname = data.get('firstname')
        lastname = data.get('lastname')
        email = data.get('email')
        mobile = data.get('mobile')
        gender = data.get('gender')
        password = data.get('password')
        

        if not email:
            return {"error": "please provide email"},400
        
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("SELECT * FROM users WHERE email = %s;",(email,))
            existing_user = cur.fetchone()

            if existing_user:
                user_data = {
                    "id": existing_user[0],
                "firstname": existing_user[1],
                "lastname": existing_user[2],
                "email": existing_user[3],
                "mobile": existing_user[4],
                "gender": existing_user[6],
                "status": existing_user[7] if len(existing_user) > 7 else "inactive"
                }
                return {
                    "message": f"Welcome {user_data['firstname']} {user_data['lastname']}, you are already registered with us.",
                    "user_details": user_data
                }, 200
            cur.execute('''
                        INSERT INTO users(firstname, lastname, email, mobile, password, gender)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING firstname, lastname, email, mobile, gender
                ''', (firstname, lastname, email, mobile, password, gender))
            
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
                "gender": new_user[5],
                "status": new_user[6]
            }

            return{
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
                message = f"Welcome {firstname}!"
                user_data = {
                    "id": user[0],
                    "firstname": user[1],
                    "lastname": user[2],
                    "email": user[3],
                    "mobile": user[4],
                    "gender": user[6],
                    "status": user[7]
                }
                cur.close()
                conn.close()
                return {
                    "message": message,
                    "session_id": session_id,
                    "user_details": user_data
                }, 200
            else:
                cur.close()
                conn.close()
                return {"error": "Invalid password"}, 401
        else:
            cur.close()
            conn.close()
            insert_api = Insertuser()
            return insert_api.post()

##day6

def status():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("ALTER TABLE users ADD COLUMN status VARCHAR(10) DEFAULT 'inactive';")
    conn.commit()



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


api.add_resource(Insertuser, '/insert_user')
api.add_resource(LoginAPI, '/login')
api.add_resource(LogoutAPI, '/logout')

if __name__ == '__main__':
    app.run(debug=True, port = 5000)