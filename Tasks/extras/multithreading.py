import threading
import psycopg2
import pandas as pd
from db import get_connection

def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
CREATE TABLE IF NOT EXISTS user_logs (
    id INTEGER,
    user_id INTEGER,
    action VARCHAR(255),
    value INTEGER,
    "timestamp" TIMESTAMP
);
"""
    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()
    print("Table ensured/created successfully")


def insert_records(records_chunk):
    conn = get_connection()   
    cursor = conn.cursor()

    query = """
    INSERT INTO user_logs (id, user_id, action, value, timestamp)
    VALUES (%s, %s, %s, %s, %s)
    """

    cursor.executemany(query, records_chunk)
    conn.commit()

    cursor.close()
    conn.close()
    print(f"Inserted chunk of {len(records_chunk)} records")
    records = list(data.itertuples(index=False, name=None))
    print(records[0])        
    print(len(records[0]))   
    exit()                   


def chunk_data(data, chunk_size):
    for i in range(0, len(data), chunk_size):
        yield data[i:i + chunk_size]

if __name__ == "__main__":
    file = "C:\\Users\\chari\\Desktop\\mine\\Training\\Tasks\\multithread.csv"
    data = pd.read_csv(file)
    records = list(data.itertuples(index =False, name=None))
    chunk_size = 100000
    threads = []

    for chunk in chunk_data(records, chunk_size):
        t = threading.Thread(target= insert_records, args =(chunk,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()
    
    print("All threads completed insertion")
