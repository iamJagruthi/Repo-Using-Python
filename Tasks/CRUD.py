from flask import Flask, request, jsonify
from flask_restful import Api, Resource
import psycopg2

app = Flask(__name__)
api = Api(app)

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="company",
        user="postgres",
        password="8500180706",
        port="5432"
    )

#adding product
class AddProduct(Resource):
    def post(self):
        data = request.get_json()

        product_id = data.get('product_id')
        product_name = data.get('product_name')

        if not product_name:
            return {"error": "Please provide product_name"}, 400

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO products (product_id, product_name) VALUES (%s, %s)",
                    (product_id, product_name))
        conn.commit()
        cur.close()
        conn.close()

        return {"message": f"Product '{product_name}' (ID: {product_id}) added successfully"}, 201

#getting products
class GetProducts(Resource):
    def get(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM products;")
        products = cur.fetchall()
        cur.close()
        conn.close()

        results = [{"product_id": p[0], "product_name": p[1]} for p in products]

        return {"products": results}, 200

#update product
class UpdateProduct(Resource):
    def put(self):
        data = request.get_json()
        product_id = data.get('product_id')
        new_name = data.get('new_name')

        if not product_id or not new_name:
            return {"error": "Please provide both product_id and new_name"}, 400

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE products SET product_name = %s WHERE product_id = %s",
                    (new_name, product_id))
        conn.commit()

        if cur.rowcount == 0:
            cur.close()
            conn.close()
            return {"error": f"No product found with ID {product_id}"}, 404

        cur.close()
        conn.close()
        return {"message": f"Product with ID {product_id} updated successfully"}, 200

#delete product
class DeleteProduct(Resource):
    def delete(self):
        data = request.get_json()
        product_id = data.get('product_id')

        if not product_id:
            return {"error": "Please provide product_id"}, 400

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
        conn.commit()

        if cur.rowcount == 0:
            cur.close()
            conn.close()
            return {"error": f"No product found with ID {product_id}"}, 404

        cur.close()
        conn.close()
        return {"message": f"Product with ID {product_id} deleted successfully"}, 200


api.add_resource(AddProduct, '/add_product')
api.add_resource(GetProducts, '/get_products')
api.add_resource(UpdateProduct, '/update_product')
api.add_resource(DeleteProduct, '/delete_product')


if __name__ == '__main__':
    app.run(debug=True)
