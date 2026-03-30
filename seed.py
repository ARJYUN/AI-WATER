"""
seed.py — pre-populate AquaCore database with realistic sample data.
Run: python seed.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models import db, Role, User, DataCenter, AI_Workload, \
    Water_Consumption, Cooling_System, Monitoring, Optimization_Log
import bcrypt
from datetime import date, timedelta
import random

app = create_app()

WORKLOAD_TYPES = ['Training', 'Inference', 'Fine-tuning', 'Data Processing', 'Simulation']

COOLING_TYPES  = [
    'Liquid Cooling', 'Air Cooling', 'Evaporative Cooling',
    'Immersion Cooling', 'Hybrid Cooling'
]

LOG_NOTES = [
    'Reduced cooling load by 12% via schedule optimisation.',
    'Deployed predictive water-usage model — savings estimated at 8%.',
    'Replaced legacy chillers; efficiency improved to 94%.',
    'Alert: water usage spike detected on Rack-7. Issue resolved.',
    'Quarterly audit completed. All parameters within SLA.',
    'Upgraded HVAC firmware; reduced idle water consumption by 5%.',
    'New AI workload onboarded; water budget adjusted accordingly.',
    'Peak summer load mitigation strategy activated.',
]

def hash_pw(pw: str) -> str:
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()


with app.app_context():
    db.create_all()

    # ── Roles ─────────────────────────────────────────────────────────────────
    admin_role = Role.query.filter_by(role_name='admin').first()
    if not admin_role:
        admin_role = Role(role_name='admin')
        db.session.add(admin_role)

    user_role = Role.query.filter_by(role_name='user').first()
    if not user_role:
        user_role = Role(role_name='user')
        db.session.add(user_role)

    db.session.flush()

    # ── Users ─────────────────────────────────────────────────────────────────
    def get_or_create_user(name, email, pw, role):
        u = User.query.filter_by(email=email).first()
        if not u:
            u = User(name=name, email=email,
                     password_hash=hash_pw(pw), role_id=role.role_id)
            db.session.add(u)
        return u

    admin = get_or_create_user('Admin User',  'admin@aquacore.com', 'admin123', admin_role)
    alice  = get_or_create_user('Alice Chen',  'alice@aquacore.com', 'user123',  user_role)
    bob    = get_or_create_user('Bob Martinez','bob@aquacore.com',   'user123',  user_role)
    carol  = get_or_create_user('Carol Singh', 'carol@aquacore.com', 'user123',  user_role)

    db.session.flush()

    # ── Data Centers ──────────────────────────────────────────────────────────
    dc_data = [
        ('AquaCore Alpha', 'Singapore'),
        ('AquaCore Beta',  'London, UK'),
        ('AquaCore Gamma', 'Phoenix, AZ'),
        ('AquaCore Delta', 'Frankfurt, DE'),
        ('AquaCore Epsilon','Tokyo, JP'),
    ]

    dcs = []
    for name, location in dc_data:
        dc = DataCenter.query.filter_by(name=name).first()
        if not dc:
            dc = DataCenter(name=name, location=location)
            db.session.add(dc)
        dcs.append(dc)

    db.session.flush()

    # ── Cooling Systems ───────────────────────────────────────────────────────
    cooling_data = [
        ('Liquid Cooling',     95.50),
        ('Evaporative Cooling',88.75),
        ('Air Cooling',        72.00),
        ('Immersion Cooling',  97.20),
        ('Hybrid Cooling',     91.30),
    ]

    for dc, (ctype, eff) in zip(dcs, cooling_data):
        existing = Cooling_System.query.filter_by(data_center_id=dc.data_center_id).first()
        if not existing:
            cs = Cooling_System(type=ctype, efficiency=eff,
                                data_center_id=dc.data_center_id)
            db.session.add(cs)

    db.session.flush()

    # ── AI Workloads ──────────────────────────────────────────────────────────
    workload_data = [
        ('GPT-4 Fine-tune',     'Fine-tuning',      dcs[0]),
        ('ResNet Image Train',  'Training',          dcs[0]),
        ('BERT Inference API',  'Inference',         dcs[1]),
        ('LLaMA-3 Training',    'Training',          dcs[1]),
        ('Stable Diffusion',    'Inference',         dcs[2]),
        ('Data Pipeline ETL',   'Data Processing',   dcs[2]),
        ('Falcon Simulation',   'Simulation',        dcs[3]),
        ('ViT Training',        'Training',          dcs[3]),
        ('Whisper ASR',         'Inference',         dcs[4]),
        ('Climate ML Model',    'Simulation',        dcs[4]),
        ('CLIP Embedding',      'Data Processing',   dcs[0]),
        ('Mixtral Inference',   'Inference',         dcs[1]),
    ]

    workloads = []
    for name, wtype, dc in workload_data:
        wl = AI_Workload.query.filter_by(name=name).first()
        if not wl:
            wl = AI_Workload(name=name, type=wtype,
                             data_center_id=dc.data_center_id)
            db.session.add(wl)
        workloads.append(wl)

    db.session.flush()

    # ── Water Consumption (25 sample records) ─────────────────────────────────
    today = date.today()
    random.seed(42)

    # Delete existing records so re-seeding is safe
    Water_Consumption.query.delete()
    db.session.flush()

    sample_records = [
        # (days_back, dc_index, workload_index, liters)
        # ── March (0-28 days back) ──────────────────────────────
        (0,  0, 0,  450.25),   # Alpha   – TODAY
        (0,  3, 6,  312.10),   # Delta   – TODAY
        (5,  1, 2,  519.75),   # Beta    – March
        (7,  2, 4,  278.00),   # Gamma   – March
        (10, 4, 8,  538.90),   # Epsilon – March
        (15, 0, 10, 403.20),   # Alpha   – March
        (18, 3, 7,  512.35),   # Delta   – March
        (20, 1, 3,  730.45),   # Beta    – March
        (22, 2, 5,  289.90),   # Gamma   – March
        (25, 4, 9,  195.60),   # Epsilon – March
        # ── February (30-58 days back) ─────────────────────────
        (33, 0, 0,  376.55),   # Alpha   – February
        (35, 1, 11, 448.60),   # Beta    – February
        (38, 2, 4,  303.80),   # Gamma   – February
        (40, 3, 6,  267.40),   # Delta   – February
        (42, 4, 9,  229.60),   # Epsilon – February
        (48, 0, 10, 590.15),   # Alpha   – February
        (50, 3, 7,  483.20),   # Delta   – February
        (52, 1, 2,  421.70),   # Beta    – February
        (55, 2, 5,  692.30),   # Gamma   – February
        (57, 4, 8,  674.25),   # Epsilon – February
        # ── January (60-88 days back) ──────────────────────────
        (63, 0, 0,  412.80),   # Alpha   – January
        (65, 1, 3,  315.85),   # Beta    – January
        (68, 2, 4,  344.75),   # Gamma   – January
        (72, 3, 6,  567.40),   # Delta   – January
        (75, 4, 8,  418.90),   # Epsilon – January
        (80, 0, 10, 490.30),   # Alpha   – January
        (82, 3, 7,  385.60),   # Delta   – January
        (85, 1, 11, 520.10),   # Beta    – January
        (87, 2, 5,  608.45),   # Gamma   – January
        (88, 4, 9,  311.70),   # Epsilon – January
    ]

    for days_back, dc_idx, wl_idx, liters in sample_records:
        rec_date = today - timedelta(days=days_back)
        dc = dcs[dc_idx % len(dcs)]
        wl = workloads[wl_idx % len(workloads)]
        rec = Water_Consumption(
            water_used_liters=liters,
            date=rec_date,
            data_center_id=dc.data_center_id,
            workload_id=wl.workload_id
        )
        db.session.add(rec)

    db.session.flush()

    # ── Monitoring Assignments ────────────────────────────────────────────────
    assignments = [
        (alice, dcs[0]), (alice, dcs[1]),
        (bob,   dcs[2]), (bob,   dcs[3]),
        (carol, dcs[4]),
    ]

    for user, dc in assignments:
        existing = Monitoring.query.filter_by(
            user_id=user.user_id,
            data_center_id=dc.data_center_id
        ).first()
        if not existing:
            m = Monitoring(user_id=user.user_id,
                           data_center_id=dc.data_center_id)
            db.session.add(m)

    db.session.flush()

    # ── Optimization Logs ─────────────────────────────────────────────────────
    if Optimization_Log.query.count() == 0:
        for i, note in enumerate(LOG_NOTES):
            dc = dcs[i % len(dcs)]
            log = Optimization_Log(data_center_id=dc.data_center_id, note=note)
            db.session.add(log)

    db.session.commit()
    print("✅  AquaCore database seeded successfully!")
    print("   Admin:  admin@aquacore.com / admin123")
    print("   Users:  alice@aquacore.com | bob@aquacore.com | carol@aquacore.com  (pw: user123)")
