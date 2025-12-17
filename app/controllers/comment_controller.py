from flask import Blueprint, redirect, url_for, flash, request, session, abort
from app.models.comment_model import Comment
from app.utils.security import validate_csrf_token

comment_bp = Blueprint('comment', __name__)

# 删除评论（仅管理员）
@comment_bp.route('/comment/delete/<int:comment_id>')
def delete(comment_id):
    # 检查管理员权限
    if session.get('role') != 'admin':
        abort(403)
    
    # 验证CSRF令牌
    if not validate_csrf_token(request.args.get('token')):
        flash('安全验证失败', 'danger')
        return redirect(request.referrer or url_for('post.index'))
    
    Comment.delete(comment_id)
    flash('评论已删除', 'info')
    return redirect(request.referrer or url_for('post.index'))
