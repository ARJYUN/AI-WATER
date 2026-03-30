from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from functools import wraps
from models import db, User, Role
import bcrypt

users_bp = Blueprint('users', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.dashboard'))
        return f(*args, **kwargs)
    return decorated


@users_bp.route('/users')
@login_required
@admin_required
def list_users():
    users = User.query.order_by(User.name).all()
    roles = Role.query.all()
    return render_template('users.html', users=users, roles=roles)


@users_bp.route('/users/add', methods=['POST'])
@login_required
@admin_required
def add_user():
    name     = request.form.get('name', '').strip()
    email    = request.form.get('email', '').strip()
    password = request.form.get('password', '')
    role_id  = request.form.get('role_id') or None

    if not name or not email or not password:
        flash('Name, email, and password are required.', 'danger')
        return redirect(url_for('users.list_users'))

    if User.query.filter_by(email=email).first():
        flash('Email already in use.', 'danger')
        return redirect(url_for('users.list_users'))

    pw_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    user = User(name=name, email=email, password_hash=pw_hash,
                role_id=int(role_id) if role_id else None)
    db.session.add(user)
    db.session.commit()
    flash(f'User "{name}" created.', 'success')
    return redirect(url_for('users.list_users'))


@users_bp.route('/users/edit/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    user.name    = request.form.get('name', user.name).strip()
    user.email   = request.form.get('email', user.email).strip()
    role_id      = request.form.get('role_id') or None
    user.role_id = int(role_id) if role_id else None

    new_pw = request.form.get('password', '')
    if new_pw:
        user.password_hash = bcrypt.hashpw(new_pw.encode('utf-8'),
                                           bcrypt.gensalt()).decode('utf-8')
    db.session.commit()
    flash('User updated.', 'success')
    return redirect(url_for('users.list_users'))


@users_bp.route('/users/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    if user_id == current_user.user_id:
        flash('You cannot delete your own account.', 'danger')
        return redirect(url_for('users.list_users'))
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('User deleted.', 'success')
    return redirect(url_for('users.list_users'))
