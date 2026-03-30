from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from models import db, DataCenter, Water_Consumption, AI_Workload, Optimization_Log
from sqlalchemy import func
from datetime import date, timedelta

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    today = date.today()
    month_start = today.replace(day=1)

    # Summary counts
    total_dc = DataCenter.query.count()
    active_workloads = AI_Workload.query.count()
    log_count = Optimization_Log.query.count()

    water_today = db.session.query(func.sum(Water_Consumption.water_used_liters)) \
        .filter(Water_Consumption.date == today).scalar() or 0

    water_month = db.session.query(func.sum(Water_Consumption.water_used_liters)) \
        .filter(Water_Consumption.date >= month_start).scalar() or 0

    return render_template('dashboard.html',
                           total_dc=total_dc,
                           active_workloads=active_workloads,
                           log_count=log_count,
                           water_today=round(float(water_today), 2),
                           water_month=round(float(water_month), 2))


@dashboard_bp.route('/api/dashboard/water-trend')
@login_required
def api_water_trend():
    """Last 30 days water consumption per data center."""
    since = date.today() - timedelta(days=29)
    rows = db.session.query(
        DataCenter.name,
        Water_Consumption.date,
        func.sum(Water_Consumption.water_used_liters).label('total')
    ).join(Water_Consumption, Water_Consumption.data_center_id == DataCenter.data_center_id) \
     .filter(Water_Consumption.date >= since) \
     .group_by(DataCenter.name, Water_Consumption.date) \
     .order_by(Water_Consumption.date).all()

    # Build {dc_name: {date_str: liters}}
    data = {}
    for name, d, total in rows:
        data.setdefault(name, {})[str(d)] = float(total)
    return jsonify(data)


@dashboard_bp.route('/api/dashboard/workload-water')
@login_required
def api_workload_water():
    """Water usage grouped by workload type."""
    rows = db.session.query(
        AI_Workload.type,
        func.sum(Water_Consumption.water_used_liters).label('total')
    ).join(Water_Consumption, Water_Consumption.workload_id == AI_Workload.workload_id) \
     .group_by(AI_Workload.type).all()

    return jsonify({r.type: float(r.total) for r in rows})
