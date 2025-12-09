from flask import Flask, request, jsonify
from flask_restful import Api, Resource
import requests
from db import get_connection

app = Flask(__name__)
api = Api(app)


def CreateCustomerTable():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS customer (
            customer_id SERIAL PRIMARY KEY,
            customer_name VARCHAR(255),
            email VARCHAR(255),
            phone VARCHAR(255),
            address TEXT
        );
    """)
    conn.commit()
    return {"message": "Customer table created successfully"}
print(CreateCustomerTable())

def create_product_table():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id SERIAL PRIMARY KEY,
            product_name VARCHAR(100) NOT NULL,
            category TEXT,
            price NUMERIC(10,2) NOT NULL
        );
    """)
    conn.commit()
    return {"message": "Products table created successfully"}
print(create_product_table())

class InsertCustomer(Resource):
    def post(self):
        data = request.get_json()
        customer_name = data['customer_name']
        email = data['email']
        phone = data['phone']
        address = data['address']
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
                INSERT INTO customer (customer_name, email, phone, address)
                VALUES (%s, %s, %s, %s)
                """, (customer_name, email, phone, address))
        conn.commit()
        return jsonify({"message":f"Welcome Customer {customer_name}, your data has been inserted successfully"})
    
class getcustomers(Resource):
    def get(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customer")
        rows = cur.fetchall()
        customers = []
        for row in rows:
            customers.append({
                "id": row[0],
                "customer_name": row[1],
                "email": row[2],
                "phone": row[3],
                "address": row[4]
            })
        return jsonify(customers)
    
class Insertproduct(Resource):
    def post(self):
        data = request.get_json()
        product_name = data['product_name']
        category = data['category']
        price = data['price']
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
                INSERT INTO products (product_name, category, price)
                VALUES (%s, %s, %s)""", (product_name, category, price))
        conn.commit()
        return jsonify({"message":f"Product {product_name} has been inserted successfully"})

def create_orders_table():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id SERIAL PRIMARY KEY,
            customer_id INTEGER REFERENCES customer(customer_id),
            product_id INTEGER REFERENCES products(product_id),
            price NUMERIC(10,2)
        );
    """)
    conn.commit()
    conn.close()
    return {"message": "Orders table created successfully"}
create_orders_table()

class PlaceOrder(Resource):
    def post(self):
        data = request.get_json()
        customer_name = data['customer_name']
        product_name = data['product_name']
        price = data['price']

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT customer_id, customer_name 
            FROM customer 
            WHERE customer_name = %s
        """, (customer_name,))
        customer_row = cur.fetchone()

        if customer_row is None:
            return ({"message": "Customer not found"}), 404

        customer_id = customer_row[0]
        customer_name = customer_row[1]   

        cur.execute("""
            SELECT product_id, product_name 
            FROM products 
            WHERE product_name = %s
        """, (product_name,))
        product_row = cur.fetchone()

        if product_row is None:
            return ({"message": "Product not found"}), 404

        product_id = product_row[0]
        product_name = product_row[1]

        cur.execute("""
            INSERT INTO orders (customer_id, product_id, price)
            VALUES (%s, %s, %s)
        """, (customer_id, product_id, price))
        conn.commit()

        
        return {
            "message": f"Order placed successfully for {customer_name} → {product_name}"
        }


class GetProducts(Resource):
    def get(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM products")
        rows = cur.fetchall()
        products = []
        for row in rows:
            products.append({
                "product_id": row[0],
                "product_name" : row[1],
                "category": row[2],
                "price": row[3]
            })
        print(products)
        return jsonify(products)

class CustomersByProduct(Resource):
    def get(self, product_id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT c.customer_id, c.customer_name, c.email, c.phone, c.address
            FROM orders o
            JOIN customer c ON o.customer_id = c.customer_id
            WHERE o.product_id = %s
        """, (product_id,))
        
        rows = cur.fetchall()

        if not rows:
            return jsonify({"message": "No customers found for this product"})

        customers = []
        for row in rows:
            customers.append({
                "customer_id": row[0],
                "customer_name": row[1],
                "email": row[2],
                "phone": row[3],
                "address": row[4]
            })

        return jsonify(customers) 

class MaskedCustomersAPI(Resource):
    def get(self):

        product_res_requested = request.args.get("product_res", "false").lower() == "true"
        products = None
        
        if product_res_requested:
            products_res = requests.get("http://localhost:5000/products")
            products = products_res.json()

        customers_res = requests.get("http://localhost:5000/customers")
        customers = customers_res.json()

        return {
            "message": "Fetched customers and products internally",
            "products": products,
            "customers": customers
        }


api.add_resource(Insertproduct, '/newproduct')
api.add_resource(InsertCustomer, '/newcustomer')

#api.add_resource(ProductsAndCustomers, "/getproducts/customers")
api.add_resource(CustomersByProduct, '/product/<int:product_id>/customers')
api.add_resource(MaskedCustomersAPI, '/products/customers')

api.add_resource(getcustomers, '/customers')
api.add_resource(GetProducts, '/products')
api.add_resource(PlaceOrder, "/place_order")

if __name__ == "__main__":
    app.run(debug=True)
