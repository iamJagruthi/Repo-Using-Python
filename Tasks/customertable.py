import psycopg2
def get_connection():
   return psycopg2.connect(
        host="localhost",
        database = "company",
        user = "postgres",
        password = "8500180706",
        port = "5432"
    )

def CreateUserTable():
    
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DROP TABLE products;" )  
    conn.commit() 
CreateUserTable()