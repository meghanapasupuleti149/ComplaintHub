from flask import Blueprint, render_template, redirect, url_for, session, request
from flask_login import login_required, current_user
from app.models.complaint import Complaint
from app.models.user import User
from app import db
from sqlalchemy import func

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('main.dashboard'))
    stats = {
        'total': Complaint.query.count(),
        'resolved': Complaint.query.filter_by(status='resolved').count(),
        'pending': Complaint.query.filter_by(status='pending').count(),
        'users': User.query.filter_by(role='user').count(),
    }
    return render_template('index.html', stats=stats)

@main_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_admin():
        return redirect(url_for('admin.dashboard'))
    my_complaints = Complaint.query.filter_by(user_id=current_user.id).order_by(Complaint.created_at.desc()).limit(5).all()
    total = Complaint.query.filter_by(user_id=current_user.id).count()
    pending = Complaint.query.filter_by(user_id=current_user.id, status='pending').count()
    in_progress = Complaint.query.filter_by(user_id=current_user.id, status='in_progress').count()
    resolved = Complaint.query.filter_by(user_id=current_user.id, status='resolved').count()
    category_data = db.session.query(
        Complaint.category, func.count(Complaint.id)
    ).filter_by(user_id=current_user.id).group_by(Complaint.category).all()
    return render_template('dashboard.html',
        my_complaints=my_complaints,
        total=total,
        pending=pending,
        in_progress=in_progress,
        resolved=resolved,
        category_data=category_data
    )

@main_bp.route("/set-language/<lang>")
def set_language(lang):
    if lang in ("en", "te"):
        session["lang"] = lang
    return redirect(request.referrer or url_for("main.dashboard"))

@main_bp.route('/about')
def about():
    return render_template('about.html')

@main_bp.route('/contact')
def contact():
    return render_template('contact.html')
