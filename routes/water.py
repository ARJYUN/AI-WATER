from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db, Water_Consumption, DataCenter, AI_Workload
from sqlalchemy import func
from datetime import date

water_bp = Blueprint('water', __name__)


@water_bp.route('/water')
@login_required
def list_water():
    query = Water_Consumption.query

    dc_filter   = request.args.get('dc_id')
    wl_filter   = request.args.get('wl_id')
    date_from   = request.args.get('date_from')
    date_to     = request.args.get('date_to')

    if dc_filter:
        query = query.filter(Water_Consumption.data_center_id == int(dc_filter))
    if wl_filter:
        query = query.filter(Water_Consumption.workload_id == int(wl_filter))
    if date_from:
        query = query.filter(Water_Consumption.date >= date_from)
    if date_to:
        query = query.filter(Water_Consumption.date <= date_to)

    records = query.order_by(Water_Consumption.date.desc()).all()

    # Aggregate per data center
    agg = db.session.query(
        DataCenter.name,
        func.sum(Water_Consumption.water_used_liters).label('total')
    ).join(Water_Consumption, Water_Consumption.data_center_id == DataCenter.data_center_id) \
     .group_by(DataCenter.name).all()

    dcs       = DataCenter.query.order_by(DataCenter.name).all()
    workloads = AI_Workload.query.order_by(AI_Workload.name).all()

    return render_template('water.html', records=records, agg=agg,
                           dcs=dcs, workloads=workloads,
                           dc_filter=dc_filter, wl_filter=wl_filter,
                           date_from=date_from, date_to=date_to)


@water_bp.route('/water/add', methods=['POST'])
@login_required
def add_water():
    liters  = request.form.get('water_used_liters')
    rec_date = request.form.get('date')
    dc_id   = request.form.get('data_center_id') or None
    wl_id   = request.form.get('workload_id') or None

    if not liters or not rec_date:
        flash('Liters and date are required.', 'danger')
        return redirect(url_for('water.list_water'))

    rec = Water_Consumption(
        water_used_liters=float(liters),
        date=rec_date,
        data_center_id=int(dc_id) if dc_id else None,
        workload_id=int(wl_id) if wl_id else None
    )
    db.session.add(rec)
    db.session.commit()
    flash('Water consumption record added.', 'success')
    return redirect(url_for('water.list_water'))


@water_bp.route('/water/edit/<int:rec_id>', methods=['POST'])
@login_required
def edit_water(rec_id):
    rec = Water_Consumption.query.get_or_404(rec_id)
    rec.water_used_liters = float(request.form.get('water_used_liters', rec.water_used_liters))
    rec.date              = request.form.get('date', str(rec.date))
    dc_id                 = request.form.get('data_center_id') or None
    wl_id                 = request.form.get('workload_id') or None
    rec.data_center_id    = int(dc_id) if dc_id else None
    rec.workload_id       = int(wl_id) if wl_id else None
    db.session.commit()
    flash('Record updated.', 'success')
    return redirect(url_for('water.list_water'))


@water_bp.route('/water/delete/<int:rec_id>', methods=['POST'])
@login_required
def delete_water(rec_id):
    rec = Water_Consumption.query.get_or_404(rec_id)
    db.session.delete(rec)
    db.session.commit()
    flash('Record deleted.', 'success')
    return redirect(url_for('water.list_water'))
