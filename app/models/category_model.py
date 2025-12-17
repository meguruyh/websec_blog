# app/models/category_model.py
from app.DB_connect import get_connection

class Category:
    @staticmethod
    def get_all():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_by_id(category_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE id=%s", (category_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def create(name):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO categories (name) VALUES (%s)",
            (name,)
        )
        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def update(category_id, name):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE categories SET name=%s WHERE id=%s",
            (name, category_id)
        )
        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def delete(category_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM categories WHERE id=%s", (category_id,))
        conn.commit()
        cursor.close()
        conn.close()
