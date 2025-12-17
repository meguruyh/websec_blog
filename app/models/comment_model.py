# app/models/comment_model.py
from app.DB_connect import get_connection

class Comment:
    @staticmethod
    def get_all():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM comments")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_by_post(post_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM comments WHERE post_id=%s", (post_id,))
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_by_id(comment_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM comments WHERE id=%s", (comment_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def create(post_id, user_id, content):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO comments (post_id, user_id, content) VALUES (%s, %s, %s)",
            (post_id, user_id, content)
        )
        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def delete(comment_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM comments WHERE id=%s", (comment_id,))
        conn.commit()
        cursor.close()
        conn.close()
