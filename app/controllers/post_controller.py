from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from app.models.post_model import Post
from app.models.comment_model import Comment
from app.models.category_model import Category
from app.utils.security import validate_csrf_token, sanitize_rich_text

post_bp = Blueprint('post', __name__)

# 首页 - 显示所有文章
@post_bp.route('/')
def index():
    posts = Post.get_all()
    return render_template('index.html', posts=posts)

# 文章详情页
@post_bp.route('/post/<int:post_id>', methods=['GET', 'POST'])
def detail(post_id):
    post = Post.get_by_id(post_id)
    if not post:
        abort(404)
    comments = Comment.get_by_post(post_id)
    
    # 处理评论提交
    if request.method == 'POST':
        if not session.get('user_id'):
            flash('请先登录后再评论', 'warning')
            return redirect(url_for('auth.login'))
        
        # 验证CSRF令牌
        if not validate_csrf_token(request.form.get('csrf_token')):
            flash('安全验证失败', 'danger')
            return redirect(url_for('post.detail', post_id=post_id))
        
        content = request.form['content']
        user_id = session.get('user_id')
        # 转义HTML防止XSS攻击
        safe_content = sanitize_rich_text(content)
        Comment.create(post_id, user_id, safe_content)
        flash('评论成功！', 'success')
        return redirect(url_for('post.detail', post_id=post_id))
    
    return render_template('post_detail.html', post=post, comments=comments)

# 创建文章
@post_bp.route('/post/create', methods=['GET', 'POST'])
def create():
    if not session.get('user_id'):
        flash('请先登录后再写文章', 'warning')
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        # 验证CSRF令牌
        if not validate_csrf_token(request.form.get('csrf_token')):
            flash('安全验证失败', 'danger')
            return redirect(url_for('post.create'))
        
        title = request.form['title']
        content = request.form['content']
        category_id = request.form['category_id']
        user_id = session.get('user_id')
        
        # 转义HTML防止XSS攻击
        safe_title = sanitize_rich_text(title)
        safe_content = sanitize_rich_text(content)
        Post.create(safe_title, safe_content, user_id, category_id)
        flash('文章发布成功！', 'success')
        return redirect(url_for('post.index'))
    
    categories = Category.get_all()
    return render_template('post_create.html', categories=categories)

# 删除文章
@post_bp.route('/post/delete/<int:post_id>')
def delete(post_id):
    current_user = session.get('user_id')
    role = session.get('role')
    post = Post.get_by_id(post_id)
    
    if not post:
        abort(404)
    
    # 权限检查：只有管理员或文章作者可以删除
    if role != 'admin' and current_user != post['user_id']:
        abort(403)
    
    Post.delete(post_id)
    flash('文章已删除！', 'info')
    return redirect(url_for('post.index'))
