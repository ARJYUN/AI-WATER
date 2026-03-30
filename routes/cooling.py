from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from functools import wraps
from models import db, Cooling_System, DataCenter

cooling_bp = Blueprint('cooling', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.dashboard'))
        return f(*args, **kwargs)
    return decorated


@cooling_bp.route('/cooling')
@login_required
def list_cooling():
    systems = Cooling_System.query.all()
    dcs     = DataCenter.query.order_by(DataCenter.name).all()
    # DCs without a cooling system
    used_dc_ids = {s.data_center_id for s in systems}
    free_dcs    = [d for d in dcs if d.data_center_id not in used_dc_ids]
    return render_template('cooling.html', systems=systems, dcs=dcs, free_dcs=free_dcs)


@cooling_bp.route('/cooling/add', methods=['POST'])
@login_required
@admin_required
def add_cooling():
    ctype      = request.form.get('type', '').strip()
    efficiency = request.form.get('efficiency')
    dc_id      = request.form.get('data_center_id') or None

    if not ctype or not efficiency:
        flash('Type and efficiency are required.', 'danger')
        return redirect(url_for('cooling.list_cooling'))

    cs = Cooling_System(type=ctype, efficiency=float(efficiency),
                        data_center_id=int(dc_id) if dc_id else None)
    db.session.add(cs)
    db.session.commit()
    flash('Cooling system added.', 'success')
    return redirect(url_for('cooling.list_cooling'))


@cooling_bp.route('/cooling/edit/<int:cooling_id>', methods=['POST'])
@login_required
@admin_required
def edit_cooling(cooling_id):
    cs = Cooling_System.query.get_or_404(cooling_id)
    cs.type       = request.form.get('type', cs.type).strip()
    cs.efficiency = float(request.form.get('efficiency', cs.efficiency))
    dc_id         = request.form.get('data_center_id') or None
    cs.data_center_id = int(dc_id) if dc_id else None
    db.session.commit()
    flash('Cooling system updated.', 'success')
    return redirect(url_for('cooling.list_cooling'))


@cooling_bp.route('/cooling/delete/<int:cooling_id>', methods=['POST'])
@login_required
@admin_required
def delete_cooling(cooling_id):
    cs = Cooling_System.query.get_or_404(cooling_id)
    db.session.delete(cs)
    db.session.commit()
    flash('Cooling system deleted.', 'success')
    return redirect(url_for('cooling.list_cooling'))
