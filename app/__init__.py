import pymysql
pymysql.install_as_MySQLdb()

from flask import Flask
from config import Config
from app.utils.security import generate_csrf_token

app = Flask(__name__)
app.config.from_object(Config)
# 将CSRF令牌函数注入到模板中
app.jinja_env.globals["csrf_token"] = generate_csrf_token

# 导入并注册所有蓝图
from app.controllers.auth_controller import auth_bp
from app.controllers.post_controller import post_bp
from app.controllers.comment_controller import comment_bp
from app.controllers.category_controller import category_bp
from app.controllers.admin_controller import admin_bp

app.register_blueprint(auth_bp)
app.register_blueprint(post_bp)
app.register_blueprint(comment_bp)
app.register_blueprint(category_bp)
app.register_blueprint(admin_bp)