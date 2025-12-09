from flask import Flask, request, jsonify
import psycopg2

app = Flask(__name__)

def get_connection():
    return psycopg2.connect(
        host = "localhost",
        database = "company",
        user = "postgres",
        password = "8500180706",
        port= "5432"
    )

@app.route('/add_product', methods  =['POST'])

def add_product():
    product_id = request.form.get('product_id')
    product_name = request.form.get('product_name')
    
    if not product_name:
        return "please provide the product name",400
    
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO products (product_id, product_name) VALUES (%s, %s)", (product_id, product_name))
    conn.commit()

    return f" Product '{product_name}' of '{product_id}' added successfully"
if __name__ == '__main__':
    app.run(debug=True)

@app.route('/get_products', methods = ['GET'])
def retrive_products():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT* FROM products;")
    products = cur.fetchall()

    results = []
    for p in products:
        results.append({
            "product_id": p[0],
            "product_name": p[1]
        })
    return {"products": results}
if __name__ == '__main__':
    app.run(debug=True)

@app.route('/product_update',methods = ['POST'])
def update_product():
    product_id = request.form.get('product_id')
    new_name = request.form.get('new_name')

    if not product_id or not new_name:
        return "Please provide both product_id and new_name",400
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("UPDATE products SET product_name = %s WHERE product_id = %s", (new_name, product_id))
    conn.commit()

    return f"Product with ID {product_id} updated successfully"
if __name__ == '__main__':
    app.run(debug=True)

@app.route('/delete_product', methods = ['DELETE'])
def delete_product():
    product_id = request.form.get('product_id')
    if not product_id:
        return "Please provide product_id",400
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
    conn.commit()
    return f"Product with ID {product_id} deleted successfully"
if __name__ == '__main__':
    app.run(debug=True)