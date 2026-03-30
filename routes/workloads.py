from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from functools import wraps
from models import db, AI_Workload, DataCenter

workloads_bp = Blueprint('workloads', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.dashboard'))
        return f(*args, **kwargs)
    return decorated


@workloads_bp.route('/workloads')
@login_required
def list_workloads():
    workloads = AI_Workload.query.order_by(AI_Workload.name).all()
    dcs = DataCenter.query.order_by(DataCenter.name).all()
    return render_template('workloads.html', workloads=workloads, dcs=dcs)


@workloads_bp.route('/workloads/add', methods=['POST'])
@login_required
@admin_required
def add_workload():
    name   = request.form.get('name', '').strip()
    wtype  = request.form.get('type', '').strip()
    dc_id  = request.form.get('data_center_id') or None

    if not name or not wtype:
        flash('Name and type are required.', 'danger')
        return redirect(url_for('workloads.list_workloads'))

    wl = AI_Workload(name=name, type=wtype,
                     data_center_id=int(dc_id) if dc_id else None)
    db.session.add(wl)
    db.session.commit()
    flash(f'Workload "{name}" added.', 'success')
    return redirect(url_for('workloads.list_workloads'))


@workloads_bp.route('/workloads/edit/<int:wl_id>', methods=['POST'])
@login_required
@admin_required
def edit_workload(wl_id):
    wl = AI_Workload.query.get_or_404(wl_id)
    wl.name           = request.form.get('name', wl.name).strip()
    wl.type           = request.form.get('type', wl.type).strip()
    dc_id             = request.form.get('data_center_id') or None
    wl.data_center_id = int(dc_id) if dc_id else None
    db.session.commit()
    flash('Workload updated.', 'success')
    return redirect(url_for('workloads.list_workloads'))


@workloads_bp.route('/workloads/delete/<int:wl_id>', methods=['POST'])
@login_required
@admin_required
def delete_workload(wl_id):
    wl = AI_Workload.query.get_or_404(wl_id)
    db.session.delete(wl)
    db.session.commit()
    flash('Workload deleted.', 'success')
    return redirect(url_for('workloads.list_workloads'))
