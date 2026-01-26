import psycopg2

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="company",
        user="postgres",
        password="xxxxxxxxxx"
    )

def show_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public';
    """)

    tables = cur.fetchall()

    if tables:
        print("Tables in 'company' database:")
        for t in tables:
            print(f" - {t[0]}")
    else:
        print("No tables found in the database.")

    cur.close()
    conn.close()


show_tables()
