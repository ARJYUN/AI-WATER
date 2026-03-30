from flask import Blueprint, render_template, jsonify
from flask_login import login_required
from models import db, DataCenter, Water_Consumption, Cooling_System, AI_Workload
from sqlalchemy import func
from datetime import date, timedelta

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/reports')
@login_required
def reports():
    return render_template('reports.html')


@reports_bp.route('/api/reports/monthly-trend')
@login_required
def api_monthly_trend():
    """Monthly water usage per data center (last 6 months)."""
    since = date.today().replace(day=1) - timedelta(days=150)
    rows = db.session.query(
        DataCenter.name,
        func.date_format(Water_Consumption.date, '%Y-%m').label('month'),
        func.sum(Water_Consumption.water_used_liters).label('total')
    ).join(Water_Consumption, Water_Consumption.data_center_id == DataCenter.data_center_id) \
     .filter(Water_Consumption.date >= since) \
     .group_by(DataCenter.name, 'month') \
     .order_by('month').all()

    data = {}
    for name, month, total in rows:
        data.setdefault(name, {})[month] = float(total)
    return jsonify(data)


@reports_bp.route('/api/reports/cooling-efficiency')
@login_required
def api_cooling_efficiency():
    """Cooling efficiency vs total water used per data center."""
    rows = db.session.query(
        DataCenter.name,
        Cooling_System.efficiency,
        func.coalesce(func.sum(Water_Consumption.water_used_liters), 0).label('total')
    ).join(Cooling_System, Cooling_System.data_center_id == DataCenter.data_center_id) \
     .outerjoin(Water_Consumption, Water_Consumption.data_center_id == DataCenter.data_center_id) \
     .group_by(DataCenter.name, Cooling_System.efficiency).all()

    return jsonify([{'name': r.name, 'efficiency': float(r.efficiency),
                     'total': float(r.total)} for r in rows])


@reports_bp.route('/api/reports/workload-breakdown')
@login_required
def api_workload_breakdown():
    """Workload type pie breakdown by count."""
    rows = db.session.query(
        AI_Workload.type,
        func.count(AI_Workload.workload_id).label('count')
    ).group_by(AI_Workload.type).all()

    return jsonify({r.type: r.count for r in rows})
