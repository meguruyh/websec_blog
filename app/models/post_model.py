# app/models/post_model.py
from app.DB_connect import get_connection

class Post:
    @staticmethod
    def get_all():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM posts")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_by_id(post_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM posts WHERE id=%s", (post_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def create(title, content, user_id, category_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO posts (title, content, user_id, category_id) VALUES (%s, %s, %s, %s)",
            (title, content, user_id, category_id)
        )
        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def update(post_id, title=None, content=None, category_id=None):
        conn = get_connection()
        cursor = conn.cursor()
        fields = []
        values = []
        if title:
            fields.append("title=%s")
            values.append(title)
        if content:
            fields.append("content=%s")
            values.append(content)
        if category_id:
            fields.append("category_id=%s")
            values.append(category_id)
        values.append(post_id)
        sql = f"UPDATE posts SET {', '.join(fields)} WHERE id=%s"
        cursor.execute(sql, values)
        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def delete(post_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM posts WHERE id=%s", (post_id,))
        conn.commit()
        cursor.close()
        conn.close()
