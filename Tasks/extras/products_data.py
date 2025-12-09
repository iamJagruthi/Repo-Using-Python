import psycopg2

def get_connection():
   return psycopg2.connect(
       host="localhost",
       database = "company",
       user = "postgres",
       password = "8500180706",
       port = "5432"
   )

def inserting_products():
    conn = get_connection()
    cur = conn.cursor()
    # Corrected SQL: The extra closing parenthesis and semicolon are removed/re-aligned
    cur.execute("""
                INSERT INTO products (product_name, category, price) VALUES
('Laptop', 'Electronics', 55000.00),
('Smartphone', 'Electronics', 25000.00),
('Headphones', 'Electronics', 1999.00),
('Bluetooth Speaker', 'Electronics', 1499.00),
('Washing Machine', 'Home Appliances', 18000.00),
('Refrigerator', 'Home Appliances', 22000.00),
('Microwave Oven', 'Home Appliances', 9000.00),
('Running Shoes', 'Footwear', 3200.00),
('Sneakers', 'Footwear', 2800.00),
('Formal Shoes', 'Footwear', 2600.00),
('T-Shirt', 'Clothing', 499.00),
('Jeans', 'Clothing', 1299.00),
('Jacket', 'Clothing', 2499.00),
('Notebook', 'Stationary', 89.00),
('Ball Pen', 'Stationary', 10.00),
('Water Bottle', 'Daily Use', 150.00),
('Bagpack', 'Daily Use', 799.00)
        ;
""")
    conn.commit()
    return {"message": "Sample products inserted successfully"}

# Run the function
inserting_products()