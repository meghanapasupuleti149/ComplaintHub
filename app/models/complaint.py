from app import db
from datetime import datetime

class Complaint(db.Model):
    __tablename__ = 'complaints'

    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    priority = db.Column(db.String(20), nullable=False, default='medium')  # low, medium, high, critical
    status = db.Column(db.String(30), nullable=False, default='pending')  # pending, reviewing, in_progress, resolved, rejected
    location = db.Column(db.String(200), nullable=True)
    image_path = db.Column(db.String(256), nullable=True)
    resolution_notes = db.Column(db.Text, nullable=True)
    is_anonymous = db.Column(db.Boolean, default=False)
    language = db.Column(db.String(10), default='en')

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_to_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)

    updates = db.relationship('ComplaintUpdate', backref='complaint', lazy='dynamic', cascade='all, delete-orphan')

    def generate_ticket_id(self):
        import random, string
        prefix = 'CH'
        suffix = ''.join(random.choices(string.digits, k=6))
        return f'{prefix}{suffix}'

    def status_badge(self):
        badges = {
            'pending': 'warning',
            'reviewing': 'info',
            'in_progress': 'primary',
            'resolved': 'success',
            'rejected': 'danger'
        }
        return badges.get(self.status, 'secondary')

    def priority_badge(self):
        badges = {
            'low': 'success',
            'medium': 'warning',
            'high': 'danger',
            'critical': 'dark'
        }
        return badges.get(self.priority, 'secondary')

    def __repr__(self):
        return f'<Complaint {self.ticket_id}>'


class ComplaintUpdate(db.Model):
    __tablename__ = 'complaint_updates'

    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id'), nullable=False)
    updated_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    old_status = db.Column(db.String(30), nullable=True)
    new_status = db.Column(db.String(30), nullable=True)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    updated_by = db.relationship('User', backref='complaint_updates')
