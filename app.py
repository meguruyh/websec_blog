from app import app
from flask import Flask
import pymysql

# 让 PyMySQL 替代 MySQLdb
pymysql.install_as_MySQLdb()

# 如果你在 app/__init__.py 已经注册了蓝图和 MySQL 配置，这里不需要重复
if __name__ == "__main__":
    app.run(debug=True)
