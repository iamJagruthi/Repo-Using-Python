from flask import Flask, jsonify
from flask_restful import Api, Resource
import psycopg2

app = Flask(__name__)
api = Api(app)

def get_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="company",
            user="postgres",
            password="8500180706",
            port="5432"
        )
        print(" Database connection successful")
        return conn
    except Exception as e:
        print(" Database connection failed:", e)
        return None

class Customers(Resource):
    def get(self):
        try:
            conn = get_connection()
            if conn is None:
                return {"error": "Database connection failed"}, 500

            cur = conn.cursor()
            cur.execute("SELECT * FROM customer;")
            rows = cur.fetchall()

            cur.close()
            conn.close()

            # Convert rows to JSON
            customers = [
                {
                    "customer_id": r[0],
                    "customer_name": r[1],
                    "email": r[2],
                    "phone": r[3],
                    "address": r[4],
                }
                for r in rows
            ]

            return jsonify(customers)

        except Exception as e:
            print(" Error occurred:", e)
            return {"error": str(e)}, 500


api.add_resource(Customers, "/customers")

if __name__ == "__main__":
    try:
        print(" Starting Flask server...")
        app.run(debug=True)
    except Exception as e:
        print(" Flask server failed to start:", e)
