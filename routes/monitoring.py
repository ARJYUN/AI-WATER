from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from functools import wraps
from models import db, Monitoring, User, DataCenter

monitoring_bp = Blueprint('monitoring', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.dashboard'))
        return f(*args, **kwargs)
    return decorated


@monitoring_bp.route('/monitoring')
@login_required
def list_monitoring():
    if current_user.is_admin:
        assignments = Monitoring.query.all()
        users = User.query.order_by(User.name).all()
        dcs   = DataCenter.query.order_by(DataCenter.name).all()
        return render_template('monitoring.html', assignments=assignments,
                               users=users, dcs=dcs, is_admin=True)
    else:
        assignments = Monitoring.query.filter_by(user_id=current_user.user_id).all()
        return render_template('monitoring.html', assignments=assignments, is_admin=False)


@monitoring_bp.route('/monitoring/add', methods=['POST'])
@login_required
@admin_required
def add_monitoring():
    user_id = request.form.get('user_id')
    dc_id   = request.form.get('data_center_id')
    if not user_id or not dc_id:
        flash('User and Data Centre are required.', 'danger')
        return redirect(url_for('monitoring.list_monitoring'))

    existing = Monitoring.query.filter_by(user_id=user_id, data_center_id=dc_id).first()
    if existing:
        flash('Assignment already exists.', 'warning')
        return redirect(url_for('monitoring.list_monitoring'))

    m = Monitoring(user_id=int(user_id), data_center_id=int(dc_id))
    db.session.add(m)
    db.session.commit()
    flash('Monitoring assignment added.', 'success')
    return redirect(url_for('monitoring.list_monitoring'))


@monitoring_bp.route('/monitoring/delete', methods=['POST'])
@login_required
@admin_required
def delete_monitoring():
    user_id = request.form.get('user_id')
    dc_id   = request.form.get('data_center_id')
    m = Monitoring.query.filter_by(user_id=user_id, data_center_id=dc_id).first_or_404()
    db.session.delete(m)
    db.session.commit()
    flash('Assignment removed.', 'success')
    return redirect(url_for('monitoring.list_monitoring'))
