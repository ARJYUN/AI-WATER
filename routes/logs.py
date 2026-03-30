from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from functools import wraps
from models import db, Optimization_Log, DataCenter

logs_bp = Blueprint('logs', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.dashboard'))
        return f(*args, **kwargs)
    return decorated


@logs_bp.route('/logs')
@login_required
def list_logs():
    query = Optimization_Log.query

    dc_filter   = request.args.get('dc_id')
    date_from   = request.args.get('date_from')
    date_to     = request.args.get('date_to')

    if dc_filter:
        query = query.filter(Optimization_Log.data_center_id == int(dc_filter))
    if date_from:
        query = query.filter(Optimization_Log.timestamp >= date_from)
    if date_to:
        query = query.filter(Optimization_Log.timestamp <= date_to + ' 23:59:59')

    logs = query.order_by(Optimization_Log.timestamp.desc()).all()
    dcs  = DataCenter.query.order_by(DataCenter.name).all()

    return render_template('logs.html', logs=logs, dcs=dcs,
                           dc_filter=dc_filter, date_from=date_from, date_to=date_to)


@logs_bp.route('/logs/add', methods=['POST'])
@login_required
@admin_required
def add_log():
    note  = request.form.get('note', '').strip()
    dc_id = request.form.get('data_center_id') or None
    if not note:
        flash('Note cannot be empty.', 'danger')
        return redirect(url_for('logs.list_logs'))
    log = Optimization_Log(note=note, data_center_id=int(dc_id) if dc_id else None)
    db.session.add(log)
    db.session.commit()
    flash('Log entry added.', 'success')
    return redirect(url_for('logs.list_logs'))


@logs_bp.route('/logs/delete/<int:log_id>', methods=['POST'])
@login_required
@admin_required
def delete_log(log_id):
    log = Optimization_Log.query.get_or_404(log_id)
    db.session.delete(log)
    db.session.commit()
    flash('Log entry deleted.', 'success')
    return redirect(url_for('logs.list_logs'))
