import psycopg2

def get_connect_to_postgre():
    return psycopg2.connect(
        host="localhost",
        user="postgres",
        password="admin",
        database="management"
    )
