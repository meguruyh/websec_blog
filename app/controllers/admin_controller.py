from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import check_password_hash
from app.models.admin import Admin
from app.utils.security import validate_csrf_token

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# 管理员登录
@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # 验证CSRF令牌
        if not validate_csrf_token(request.form.get('csrf_token')):
            flash('安全验证失败', 'danger')
            return redirect(url_for('admin.login'))
        
        username = request.form['username']
        password = request.form['password']
        admin = Admin.login(username)
        
        # 验证密码
        if admin and check_password_hash(admin['password'], password):
            session['admin_id'] = admin['id']
            session['role'] = 'admin'
            flash('管理员登录成功', 'success')
            return redirect(url_for('admin.dashboard'))
        flash('账号或密码错误', 'danger')
    return render_template('admin_login.html')

# 管理后台首页
@admin_bp.route('/dashboard')
def dashboard():
    # 检查管理员权限
    if session.get('role') != 'admin':
        abort(403)
    return render_template('admin.html')
