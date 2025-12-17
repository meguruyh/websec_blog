import secrets
import html
from flask import session

# 生成CSRF令牌
def generate_csrf_token():
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_hex(16)
        session["_csrf_token"] = token
    return token

# 验证CSRF令牌
def validate_csrf_token(token):
    if not token:
        return False
    return token == session.get("_csrf_token")

# 转义HTML防止XSS
def sanitize_rich_text(value):
    return html.escape(value, quote=True)

