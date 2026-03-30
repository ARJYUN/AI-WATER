from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
from models import db, DataCenter

dc_bp = Blueprint('datacenters', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.dashboard'))
        return f(*args, **kwargs)
    return decorated


@dc_bp.route('/datacenters')
@login_required
def list_datacenters():
    dcs = DataCenter.query.order_by(DataCenter.name).all()
    return render_template('datacenters.html', dcs=dcs)


@dc_bp.route('/datacenters/add', methods=['POST'])
@login_required
@admin_required
def add_datacenter():
    name     = request.form.get('name', '').strip()
    location = request.form.get('location', '').strip()
    if not name or not location:
        flash('Name and location are required.', 'danger')
        return redirect(url_for('datacenters.list_datacenters'))
    dc = DataCenter(name=name, location=location)
    db.session.add(dc)
    db.session.commit()
    flash(f'Data centre "{name}" added.', 'success')
    return redirect(url_for('datacenters.list_datacenters'))


@dc_bp.route('/datacenters/edit/<int:dc_id>', methods=['POST'])
@login_required
@admin_required
def edit_datacenter(dc_id):
    dc = DataCenter.query.get_or_404(dc_id)
    dc.name     = request.form.get('name', dc.name).strip()
    dc.location = request.form.get('location', dc.location).strip()
    db.session.commit()
    flash('Data centre updated.', 'success')
    return redirect(url_for('datacenters.list_datacenters'))


@dc_bp.route('/datacenters/delete/<int:dc_id>', methods=['POST'])
@login_required
@admin_required
def delete_datacenter(dc_id):
    dc = DataCenter.query.get_or_404(dc_id)
    db.session.delete(dc)
    db.session.commit()
    flash('Data centre deleted.', 'success')
    return redirect(url_for('datacenters.list_datacenters'))
