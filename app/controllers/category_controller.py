from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort
from app.models.category_model import Category
from app.utils.security import validate_csrf_token, sanitize_rich_text

category_bp = Blueprint('category', __name__)

# 分类列表页面
@category_bp.route('/categories')
def list_categories():
    categories = Category.get_all()
    return render_template('category_list.html', categories=categories)

# 创建分类（仅管理员）
@category_bp.route('/category/create', methods=['POST'])
def create():
    # 检查管理员权限
    if session.get('role') != 'admin':
        abort(403)
    
    # 验证CSRF令牌
    if not validate_csrf_token(request.form.get('csrf_token')):
        flash('安全验证失败', 'danger')
        return redirect(url_for('category.list_categories'))
    
    name = sanitize_rich_text(request.form['name'])
    Category.create(name)
    flash('分类创建成功', 'success')
    return redirect(url_for('category.list_categories'))

# 删除分类（仅管理员）
@category_bp.route('/category/delete/<int:category_id>', methods=['POST'])
def delete(category_id):
    # 检查管理员权限
    if session.get('role') != 'admin':
        abort(403)
    
    # 验证CSRF令牌
    if not validate_csrf_token(request.form.get('csrf_token')):
        flash('安全验证失败', 'danger')
        return redirect(url_for('category.list_categories'))
    
    Category.delete(category_id)
    flash('分类已删除', 'info')
    return redirect(url_for('category.list_categories'))
