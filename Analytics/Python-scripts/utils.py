import psycopg2
import pandas as pd

def connect_db():
    return psycopg2.connect(
        #type in your database connection settings here
        host="localhost",
        dbname="online",
        user="postgres",
        password="20goatsh",
        port="5432"
    )

def run_query(query: str):
    conn = connect_db()
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df