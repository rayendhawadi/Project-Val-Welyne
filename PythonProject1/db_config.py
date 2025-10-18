import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    'host': 'localhost',
    'database': 'user',
    'user': 'root',
    'password': '',
    'auth_plugin': 'mysql_native_password'
}

def create_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Erreur MySQL: {e}")
        return None