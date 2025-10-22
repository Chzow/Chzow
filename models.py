from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """User model for authentication and authorization"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='requester')  # requester, approver, admin
    department = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    submitted_requests = db.relationship('AccessRequest', back_populates='requester',
                                        foreign_keys='AccessRequest.requester_id')
    approved_requests = db.relationship('AccessRequest', back_populates='approver',
                                       foreign_keys='AccessRequest.approver_id')
    audit_logs = db.relationship('AuditLog', back_populates='user', lazy='dynamic')

    def set_password(self, password):
        """Hash and set user password"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        """Check if user has admin role"""
        return self.role == 'admin'

    def is_approver(self):
        """Check if user can approve requests"""
        return self.role in ['approver', 'admin']

    def __repr__(self):
        return f'<User {self.username}>'


class System(db.Model):
    """Systems/Applications that can be requested"""
    __tablename__ = 'systems'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))  # e.g., 'Cloud', 'Development', 'Communication'
    requires_approval = db.Column(db.Boolean, default=True)
    is_active = db.Column(db.Boolean, default=True)
    access_levels = db.Column(db.Text)  # JSON string of available access levels
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    access_requests = db.relationship('AccessRequest', back_populates='system', lazy='dynamic')

    def __repr__(self):
        return f'<System {self.name}>'


class AccessRequest(db.Model):
    """Access requests submitted by users"""
    __tablename__ = 'access_requests'

    id = db.Column(db.Integer, primary_key=True)

    # Request details
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    system_id = db.Column(db.Integer, db.ForeignKey('systems.id'), nullable=False)
    access_level = db.Column(db.String(50), nullable=False)  # e.g., 'Read', 'Write', 'Admin'
    justification = db.Column(db.Text, nullable=False)

    # Employee information (for new hires)
    employee_name = db.Column(db.String(120))
    employee_email = db.Column(db.String(120))
    employee_department = db.Column(db.String(100))
    start_date = db.Column(db.Date)
    manager_name = db.Column(db.String(120))

    # Status and workflow
    status = db.Column(db.String(20), nullable=False, default='pending')  # pending, approved, rejected, provisioned
    priority = db.Column(db.String(20), default='normal')  # low, normal, high, urgent

    # Approval information
    approver_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    approval_date = db.Column(db.DateTime)
    approval_notes = db.Column(db.Text)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    requester = db.relationship('User', foreign_keys=[requester_id], back_populates='submitted_requests')
    approver = db.relationship('User', foreign_keys=[approver_id], back_populates='approved_requests')
    system = db.relationship('System', back_populates='access_requests')
    audit_logs = db.relationship('AuditLog', back_populates='access_request', lazy='dynamic')

    def __repr__(self):
        return f'<AccessRequest {self.id} - {self.status}>'


class AuditLog(db.Model):
    """Audit trail for all actions in the system"""
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    access_request_id = db.Column(db.Integer, db.ForeignKey('access_requests.id'))
    action = db.Column(db.String(100), nullable=False)  # e.g., 'request_created', 'request_approved'
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    # Relationships
    user = db.relationship('User', back_populates='audit_logs')
    access_request = db.relationship('AccessRequest', back_populates='audit_logs')

    def __repr__(self):
        return f'<AuditLog {self.id} - {self.action}>'
