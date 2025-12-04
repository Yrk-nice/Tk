from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.admin import bp
from app.models import db, User, Role, SystemSetting
from functools import wraps

from tools.baidu_scraper import fetch_baidu_news

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            flash('您没有权限访问此页面。')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/users')
@login_required
@admin_required
def users():
    users = User.query.all()
    roles = Role.query.all()
    return render_template('admin/users.html', users=users, roles=roles)

@bp.route('/users/add', methods=['POST'])
@login_required
@admin_required
def add_user():
    username = request.form['username']
    password = request.form['password']
    role_id = request.form['role_id']
    
    if User.query.filter_by(username=username).first():
        flash('用户名已存在。')
        return redirect(url_for('admin.users'))
        
    user = User(username=username, role_id=role_id)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    flash('用户添加成功。')
    return redirect(url_for('admin.users'))

@bp.route('/users/delete/<int:user_id>')
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.username == 'admin':
        flash('无法删除默认管理员用户。')
        return redirect(url_for('admin.users'))
        
    db.session.delete(user)
    db.session.commit()
    flash('用户删除成功。')
    return redirect(url_for('admin.users'))

@bp.route('/settings', methods=['GET', 'POST'])
@login_required
@admin_required
def settings():
    if request.method == 'POST':
        app_name = request.form.get('app_name')
        app_logo = request.form.get('app_logo')
        
        # Update app_name
        setting_name = SystemSetting.query.filter_by(key='app_name').first()
        if not setting_name:
            setting_name = SystemSetting(key='app_name')
            db.session.add(setting_name)
        setting_name.value = app_name
        
        # Update app_logo
        setting_logo = SystemSetting.query.filter_by(key='app_logo').first()
        if not setting_logo:
            setting_logo = SystemSetting(key='app_logo')
            db.session.add(setting_logo)
        setting_logo.value = app_logo
        
        db.session.commit()
        flash('设置已更新。')
        return redirect(url_for('admin.settings'))
        
    app_name = SystemSetting.query.filter_by(key='app_name').first()
    app_logo = SystemSetting.query.filter_by(key='app_logo').first()
    return render_template('admin/settings.html', 
                           app_name=app_name.value if app_name else '',
                           app_logo=app_logo.value if app_logo else '')

@bp.route('/search')
@login_required
def search():
    keyword = request.args.get('keyword')
    results = []
    if keyword:
        results = fetch_baidu_news(keyword)
    return render_template('admin/search.html', keyword=keyword, results=results)
