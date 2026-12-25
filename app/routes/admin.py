from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models.complaint import Complaint, ComplaintUpdate
from app.models.user import User
from sqlalchemy import func
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Admin access required.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated

STATUSES = ['pending', 'reviewing', 'in_progress', 'resolved', 'rejected']
PRIORITIES = ['low', 'medium', 'high', 'critical']
CATEGORIES = ['Infrastructure', 'Education', 'Health', 'Environment', 'Water Supply',
              'Electricity', 'Sanitation', 'Roads', 'Public Safety', 'Other']

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total = Complaint.query.count()
    pending = Complaint.query.filter_by(status='pending').count()
    in_progress = Complaint.query.filter_by(status='in_progress').count()
    resolved = Complaint.query.filter_by(status='resolved').count()
    rejected = Complaint.query.filter_by(status='rejected').count()
    reviewing = Complaint.query.filter_by(status='reviewing').count()
    total_users = User.query.filter_by(role='user').count()
    recent = Complaint.query.order_by(Complaint.created_at.desc()).limit(8).all()
    # category_data = db.session.query(
    #     Complaint.category, func.count(Complaint.id)
    # ).group_by(Complaint.category).all()
    status_data = db.session.query(
        Complaint.status, func.count(Complaint.id)
    ).group_by(Complaint.status).all()
    priority_data = db.session.query(
        Complaint.priority, func.count(Complaint.id)
    ).group_by(Complaint.priority).all()
    now = datetime.utcnow()
    monthly = []
    for i in range(5, -1, -1):
        d = now - timedelta(days=30 * i)
        count = Complaint.query.filter(
            func.strftime('%Y-%m', Complaint.created_at) == d.strftime('%Y-%m')
        ).count()
        monthly.append({'month': d.strftime('%b %Y'), 'count': count})
    return render_template('admin/dashboard.html',
        total=total, pending=pending, in_progress=in_progress,
        resolved=resolved, rejected=rejected, reviewing=reviewing,
        total_users=total_users, recent=recent,
        # category_data=category_data, 
        status_data=status_data,
        priority_data=priority_data, monthly=monthly
    )

@admin_bp.route('/complaints')
@login_required
@admin_required
def complaints():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    category_filter = request.args.get('category', '')
    priority_filter = request.args.get('priority', '')
    search = request.args.get('search', '').strip()
    query = Complaint.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    if category_filter:
        query = query.filter_by(category=category_filter)
    if priority_filter:
        query = query.filter_by(priority=priority_filter)
    if search:
        query = query.filter(
            db.or_(
                Complaint.title.ilike(f'%{search}%'),
                Complaint.ticket_id.ilike(f'%{search}%'),
                Complaint.description.ilike(f'%{search}%')
            )
        )
    complaints = query.order_by(Complaint.created_at.desc()).paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/complaints.html',
        complaints=complaints, statuses=STATUSES, categories=CATEGORIES, priorities=PRIORITIES,
        status_filter=status_filter, category_filter=category_filter,
        priority_filter=priority_filter, search=search
    )

@admin_bp.route('/complaint/<int:complaint_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def complaint_detail(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    admins = User.query.filter_by(role='admin').all()
    if request.method == 'POST':
        new_status = request.form.get('status')
        new_priority = request.form.get('priority')
        message = request.form.get('message', '').strip()
        assigned_to_id = request.form.get('assigned_to_id', type=int)
        resolution_notes = request.form.get('resolution_notes', '').strip()
        if not message:
            flash('Please provide an update message.', 'danger')
        else:
            old_status = complaint.status
            if new_status and new_status in STATUSES:
                complaint.status = new_status
            if new_priority and new_priority in PRIORITIES:
                complaint.priority = new_priority
            if assigned_to_id:
                complaint.assigned_to_id = assigned_to_id
            if resolution_notes:
                complaint.resolution_notes = resolution_notes
            if complaint.status == 'resolved' and not complaint.resolved_at:
                complaint.resolved_at = datetime.utcnow()
            complaint.updated_at = datetime.utcnow()
            update = ComplaintUpdate(
                complaint_id=complaint.id,
                updated_by_id=current_user.id,
                old_status=old_status,
                new_status=complaint.status,
                message=message
            )
            db.session.add(update)
            db.session.commit()
            flash('Complaint updated successfully!', 'success')
            return redirect(url_for('admin.complaint_detail', complaint_id=complaint.id))
    updates = complaint.updates.order_by(ComplaintUpdate.created_at.asc()).all()
    return render_template('admin/complaint_detail.html',
        complaint=complaint, updates=updates,
        statuses=STATUSES, priorities=PRIORITIES, admins=admins
    )

@admin_bp.route('/users')
@login_required
@admin_required
def users():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    role_filter = request.args.get('role', '')
    query = User.query
    if search:
        query = query.filter(
            db.or_(
                User.username.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
                User.full_name.ilike(f'%{search}%')
            )
        )
    if role_filter:
        query = query.filter_by(role=role_filter)
    users = query.order_by(User.created_at.desc()).paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/users.html', users=users, search=search, role_filter=role_filter)

@admin_bp.route('/user/<int:user_id>/toggle')
@login_required
@admin_required
def toggle_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot deactivate your own account.", 'danger')
    else:
        user.is_active_account = not user.is_active_account
        db.session.commit()
        status = 'activated' if user.is_active_account else 'deactivated'
        flash(f'User {user.username} has been {status}.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/user/<int:user_id>/make-admin')
@login_required
@admin_required
def make_admin(user_id):
    user = User.query.get_or_404(user_id)
    user.role = 'admin' if user.role == 'user' else 'user'
    db.session.commit()
    flash(f'User role updated to {user.role}.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/analytics')
@login_required
@admin_required
def analytics():
    category_data = db.session.query(Complaint.category, func.count(Complaint.id)).group_by(Complaint.category).all()
    status_data = db.session.query(Complaint.status, func.count(Complaint.id)).group_by(Complaint.status).all()
    priority_data = db.session.query(Complaint.priority, func.count(Complaint.id)).group_by(Complaint.priority).all()
    now = datetime.utcnow()
    monthly = []
    for i in range(11, -1, -1):
        d = now - timedelta(days=30 * i)
        count = Complaint.query.filter(
            func.strftime('%Y-%m', Complaint.created_at) == d.strftime('%Y-%m')
        ).count()
        monthly.append({'month': d.strftime('%b %Y'), 'count': count})
    top_categories = sorted(category_data, key=lambda x: x[1], reverse=True)[:5]
    avg_resolve_time = None
    resolved_complaints = Complaint.query.filter(
        Complaint.status == 'resolved', Complaint.resolved_at.isnot(None)
    ).all()
    if resolved_complaints:
        total_time = sum((c.resolved_at - c.created_at).total_seconds() for c in resolved_complaints)
        avg_resolve_time = round(total_time / len(resolved_complaints) / 3600, 1)
    return render_template('admin/analytics.html',
        category_data=category_data, status_data=status_data,
        priority_data=priority_data, monthly=monthly,
        top_categories=top_categories, avg_resolve_time=avg_resolve_time,
        total_resolved=len(resolved_complaints)
    )
