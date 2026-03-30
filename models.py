from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class Role(db.Model):
    __tablename__ = 'Role'
    role_id   = db.Column(db.Integer, primary_key=True, autoincrement=True)
    role_name = db.Column(db.String(50), unique=True, nullable=False)
    users     = db.relationship('User', backref='role', lazy=True)

    def __repr__(self):
        return f'<Role {self.role_name}>'


class User(UserMixin, db.Model):
    __tablename__ = 'User'
    user_id       = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role_id       = db.Column(db.Integer, db.ForeignKey('Role.role_id'))

    monitorings   = db.relationship('Monitoring', backref='user', lazy=True,
                                    cascade='all, delete-orphan')

    def get_id(self):
        return str(self.user_id)

    @property
    def is_admin(self):
        return self.role.role_name == 'admin' if self.role else False

    def __repr__(self):
        return f'<User {self.email}>'


class DataCenter(db.Model):
    __tablename__ = 'DataCenter'
    data_center_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name           = db.Column(db.String(100), nullable=False)
    location       = db.Column(db.String(150), nullable=False)

    workloads         = db.relationship('AI_Workload',     backref='data_center', lazy=True)
    water_records     = db.relationship('Water_Consumption', backref='data_center', lazy=True,
                                         cascade='all, delete-orphan')
    cooling_system    = db.relationship('Cooling_System',  backref='data_center',
                                         uselist=False, lazy=True, cascade='all, delete-orphan')
    optimization_logs = db.relationship('Optimization_Log', backref='data_center', lazy=True)
    monitorings       = db.relationship('Monitoring',      backref='data_center', lazy=True,
                                         cascade='all, delete-orphan')

    def __repr__(self):
        return f'<DataCenter {self.name}>'


class AI_Workload(db.Model):
    __tablename__ = 'AI_Workload'
    workload_id    = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name           = db.Column(db.String(100), nullable=False)
    type           = db.Column(db.String(50),  nullable=False)
    data_center_id = db.Column(db.Integer,
                                db.ForeignKey('DataCenter.data_center_id', ondelete='SET NULL'),
                                nullable=True)

    water_records  = db.relationship('Water_Consumption', backref='workload', lazy=True)

    def __repr__(self):
        return f'<AI_Workload {self.name}>'


class Water_Consumption(db.Model):
    __tablename__ = 'Water_Consumption'
    water_id          = db.Column(db.Integer, primary_key=True, autoincrement=True)
    water_used_liters = db.Column(db.Numeric(10, 2), nullable=False)
    date              = db.Column(db.Date, nullable=False)
    data_center_id    = db.Column(db.Integer,
                                   db.ForeignKey('DataCenter.data_center_id', ondelete='CASCADE'),
                                   nullable=True)
    workload_id       = db.Column(db.Integer,
                                   db.ForeignKey('AI_Workload.workload_id', ondelete='SET NULL'),
                                   nullable=True)

    def __repr__(self):
        return f'<WaterConsumption {self.date} {self.water_used_liters}L>'


class Cooling_System(db.Model):
    __tablename__ = 'Cooling_System'
    cooling_id     = db.Column(db.Integer, primary_key=True, autoincrement=True)
    type           = db.Column(db.String(100),  nullable=False)
    efficiency     = db.Column(db.Numeric(5, 2), nullable=False)
    data_center_id = db.Column(db.Integer,
                                db.ForeignKey('DataCenter.data_center_id', ondelete='CASCADE'),
                                nullable=True, unique=True)

    def __repr__(self):
        return f'<CoolingSystem {self.type} {self.efficiency}%>'


class Monitoring(db.Model):
    __tablename__ = 'Monitoring'
    user_id        = db.Column(db.Integer, db.ForeignKey('User.user_id', ondelete='CASCADE'),
                                primary_key=True)
    data_center_id = db.Column(db.Integer,
                                db.ForeignKey('DataCenter.data_center_id', ondelete='CASCADE'),
                                primary_key=True)

    def __repr__(self):
        return f'<Monitoring user={self.user_id} dc={self.data_center_id}>'


class Optimization_Log(db.Model):
    __tablename__ = 'Optimization_Log'
    log_id         = db.Column(db.Integer, primary_key=True, autoincrement=True)
    data_center_id = db.Column(db.Integer,
                                db.ForeignKey('DataCenter.data_center_id', ondelete='SET NULL'),
                                nullable=True)
    timestamp      = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    note           = db.Column(db.Text)

    def __repr__(self):
        return f'<OptLog {self.log_id}>'
