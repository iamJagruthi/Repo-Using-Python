import pandas as pd
import psycopg2

conn = psycopg2.connect(
    host = "localhost",
    database = "company",
    user = "postgres",
    password = "xxxxxxxxxxx",
    port = "5432"
)

query = "SELECT * FROM customer;"
df = pd.read_sql_query(query, conn)

print(df)
conn.close()
