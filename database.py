import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    conn = psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host="localhost"
    )
    return conn

def get_user_vpn(telegram_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT vpn_ip, preshared_key FROM users WHERE telegram_id = %s",
        (telegram_id,)
    )

    result = cur.fetchone()

    cur.close()
    conn.close()

    return result

def get_user_config_path(telegram_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT config_path FROM users WHERE telegram_id = %s",
        (telegram_id,)
    )

    result = cur.fetchone()

    cur.close()
    conn.close()

    return result