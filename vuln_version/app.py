from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
)
from markupsafe import Markup

from config import Config
from db import get_connection

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY  # 与安全版共用同库，但此处演示漏洞


def fetch_all(sql):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data


def fetch_one(sql):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql)
    data = cursor.fetchone()
    cursor.close()
    conn.close()
    return data


def execute(sql):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql)
    conn.commit()
    cursor.close()
    conn.close()


@app.route("/")
def index():
    keyword = request.args.get("q", "")
    base_sql = "SELECT * FROM posts"
    if keyword:
        # 漏洞点：直接拼接用户输入，触发 SQL 注入
        base_sql += f" WHERE title LIKE '%{keyword}%' OR content LIKE '%{keyword}%'"
    posts = fetch_all(base_sql + " ORDER BY id DESC")
    return render_template("index.html", posts=posts, keyword=keyword)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        # 漏洞点：明文密码 + 未校验重复用户名
        sql = (
            "INSERT INTO users (username, password) "
            f"VALUES ('{username}', '{password}')"
        )
        execute(sql)
        flash("注册成功，请登录", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        sql = (
            "SELECT * FROM users "
            f"WHERE username='{username}' AND password='{password}' LIMIT 1"
        )
        # 漏洞点：基于字符串拼接的 SQL 登录校验
        user = fetch_one(sql)
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user.get("role", "user")
            flash("登录成功", "success")
            return redirect(url_for("index"))
        flash("用户名或密码错误", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("已退出", "info")
    return redirect(url_for("index"))


@app.route("/post/create", methods=["GET", "POST"])
def post_create():
    if not session.get("user_id"):
        flash("请先登录再写文章", "warning")
        return redirect(url_for("login"))
    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]
        category_id = request.form.get("category_id", "")
        sql = (
            "INSERT INTO posts (title, content, user_id, category_id) "
            f"VALUES ('{title}', '{content}', {session['user_id']}, {category_id or 'NULL'})"
        )
        # 漏洞点：未做任何过滤，可注入脚本或破坏 SQL
        execute(sql)
        flash("文章发布成功", "success")
        return redirect(url_for("index"))
    categories = fetch_all("SELECT * FROM categories")
    return render_template("post_create.html", categories=categories)


@app.route("/post/<int:post_id>", methods=["GET", "POST"])
def post_detail(post_id):
    post = fetch_one(f"SELECT * FROM posts WHERE id={post_id}")
    if not post:
        flash("文章不存在", "warning")
        return redirect(url_for("index"))
    if request.method == "POST":
        content = request.form["content"]
        sql = (
            "INSERT INTO comments (post_id, user_id, content) "
            f"VALUES ({post_id}, {session.get('user_id') or 'NULL'}, '{content}')"
        )
        # 漏洞点：未校验登录 + 未过滤 XSS
        execute(sql)
        flash("评论已提交", "success")
        return redirect(url_for("post_detail", post_id=post_id))
    comments = fetch_all(f"SELECT * FROM comments WHERE post_id={post_id} ORDER BY id DESC")
    return render_template(
        "post_detail.html",
        post=post,
        comments=[{**c, "safe_content": Markup(c["content"])} for c in comments],
    )


@app.route("/post/delete/<int:post_id>")
def post_delete(post_id):
    # 漏洞点：GET 请求即可删除，且未校验权限
    execute(f"DELETE FROM posts WHERE id={post_id}")
    flash("文章已删除", "info")
    return redirect(url_for("index"))


@app.route("/categories", methods=["GET", "POST"])
def categories():
    if request.method == "POST":
        name = request.form["name"]
        execute(f"INSERT INTO categories (name) VALUES ('{name}')")
        flash("分类创建成功", "success")
        return redirect(url_for("categories"))
    data = fetch_all("SELECT * FROM categories ORDER BY id DESC")
    return render_template("category_list.html", categories=data)


@app.route("/category/delete/<int:category_id>")
def category_delete(category_id):
    execute(f"DELETE FROM categories WHERE id={category_id}")
    flash("分类已删除", "info")
    return redirect(url_for("categories"))


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        sql = (
            "SELECT * FROM users "
            f"WHERE username='{username}' AND password='{password}' AND role='admin'"
        )
        admin = fetch_one(sql)
        if admin:
            session["is_admin"] = True
            session["username"] = admin["username"]
            flash("管理员登录成功", "success")
            return redirect(url_for("admin_dashboard"))
        flash("管理员账号错误", "danger")
    return render_template("admin_login.html")


@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("is_admin"):
        flash("请先登录管理员账号", "warning")
        return redirect(url_for("admin_login"))
    stats = {
        "users": fetch_one("SELECT COUNT(*) AS c FROM users")["c"],
        "posts": fetch_one("SELECT COUNT(*) AS c FROM posts")["c"],
        "comments": fetch_one("SELECT COUNT(*) AS c FROM comments")["c"],
    }
    comments = fetch_all("SELECT * FROM comments ORDER BY id DESC LIMIT 10")
    return render_template("admin.html", stats=stats, comments=comments)


@app.route("/admin/comment/delete/<int:comment_id>")
def admin_delete_comment(comment_id):
    if not session.get("is_admin"):
        flash("无权限", "danger")
        return redirect(url_for("admin_login"))
    # 漏洞点：GET + 无 CSRF
    execute(f"DELETE FROM comments WHERE id={comment_id}")
    flash("评论已删除", "info")
    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    app.run(debug=True, host='127.0.0.1', port=7000)

