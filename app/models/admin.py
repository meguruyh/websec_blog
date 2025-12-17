# app/models/admin.py
from app.DB_connect import get_connection

class Admin:
    @staticmethod
    def get_all():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE role='admin'")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def login(username):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, password FROM users WHERE username=%s AND role='admin'",
            (username,),
        )
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result