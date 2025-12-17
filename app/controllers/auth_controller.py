from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from app.models.user_model import User
from app.utils.security import validate_csrf_token

auth_bp = Blueprint('auth', __name__)

# 用户登录
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # 验证CSRF令牌
        if not validate_csrf_token(request.form.get('csrf_token')):
            flash('安全验证失败', 'danger')
            return redirect(url_for('auth.login'))
        
        username = request.form['username']
        password = request.form['password']
        user = User.get_by_username(username)
        
        # 验证密码
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash('登录成功！', 'success')
            return redirect(url_for('post.index'))
        else:
            flash('用户名或密码错误！', 'danger')
    return render_template('login.html')

# 用户注册
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # 验证CSRF令牌
        if not validate_csrf_token(request.form.get('csrf_token')):
            flash('安全验证失败', 'danger')
            return redirect(url_for('auth.register'))
        
        username = request.form['username']
        password = request.form['password']
        # 密码加密存储
        password_hash = generate_password_hash(password)
        User.create(username, password_hash)
        flash('注册成功，请登录！', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html')

# 用户注销
@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('已注销', 'info')
    return redirect(url_for('auth.login'))
