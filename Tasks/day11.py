from flask import Flask, request, jsonify
from flask_restful import Api, Resource
from db import get_connection

app = Flask(__name__)
api = Api(app)

#conditional api
class ConditionalAPI(Resource):
    def get(self):
        filters = []
        values = []

        for key in ["product_id","product_name","category","price"]:
            value = request.args.get(key)
            if value:
                filters.append(f"{key} = %s")
                values.append(value)
        query = "SELECT * FROM products"       

        if filters:
            query += " WHERE " + " AND ".join(filters)

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, tuple(values))
        rows = cur.fetchall()

        products = []
        for row in rows:
            products.append({
                "product_id": row[0],
                "product_name": row[1],
                "category": row[2],
                "price": float(row[3])
            })

        cur.close()
        conn.close()
        return {"products": products}, 200

# class DynamicWhereCondition(Resource):
#     def get(self):
#         filters = []
#         values = []

#         valid_columns = ["product_id", "product_name", "category", "price"]

#         for column in valid_columns:
#             value = request.args.get(column)
#             if value:
#                 filters.append(f"{column} = %s")
#                 values.append(value)

#         query = "SELECT * FROM products"

#         if filters:
#             query += " WHERE " + " AND ".join(filters)

#         conn = get_connection()
#         cur = conn.cursor()
#         cur.execute(query, tuple(values))
#         rows = cur.fetchall()

#         products = []
#         for row in rows:
#             products.append({
#                 "product_id": row[0],
#                 "product_name": row[1],
#                 "category": row[2],
#                 "price": float(row[3]) 
#             })

#         cur.close()
#         conn.close()

#         if not products:
#             return {"message": "No matching products found"}, 404

#         return {"products": products}, 200


# api.add_resource(DynamicWhereCondition, "/product")
api.add_resource(ConditionalAPI,"/product")

if __name__ == "__main__":
    app.run(debug=True)   

