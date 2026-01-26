from flask import Flask, request, jsonify
import psycopg2

app = Flask(__name__)

conn = psycopg2.connect(
    host = "localhost",
    database = "company",
    user = "postgres",
    password = "xxxxxxxxx",
    port = "5432"
)

@app.route('/add_customer', methods = ['POST'])
def add_customer():
    try:
        cursor = conn.cursor()
        customer_name = request.json.get("customer_name","Kashyal Mehta")

        query = "INSERT INTO customers(customer_name)VALUES (%s);"
        cursor.execute(query, customer_name,)
        conn.commit()

        return jsonify({"message": f"Customer '{customer_name}' added succesfully"})
    
    except Exception as e:
        return jsonify({"error": str(e)})

# if __name__ == '__main__':
#     app.run(debug = True)    
