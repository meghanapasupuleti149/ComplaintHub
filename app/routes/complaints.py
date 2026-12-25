from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, send_from_directory
from flask_login import login_required, current_user
from app import db
from app.models.complaint import Complaint, ComplaintUpdate
from app.models.user import User
import os, uuid
from datetime import datetime
from werkzeug.utils import secure_filename

complaints_bp = Blueprint('complaints', __name__)

CATEGORIES = ['Infrastructure', 'Education', 'Health', 'Environment', 'Water Supply',
              'Electricity', 'Sanitation', 'Roads', 'Public Safety', 'Other']
PRIORITIES = ['low', 'medium', 'high', 'critical']

def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def generate_ticket_id():
    import random, string
    while True:
        tid = 'CH' + ''.join(random.choices(string.digits, k=6))
        if not Complaint.query.filter_by(ticket_id=tid).first():
            return tid

@complaints_bp.route('/submit', methods=['GET', 'POST'])
@login_required
def submit():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', '')
        priority = request.form.get('priority', 'medium')
        location = request.form.get('location', '').strip()
        is_anonymous = request.form.get('is_anonymous') == 'on'
        lang = request.form.get('language', 'en')
        if not all([title, description, category]):
            flash('Title, description, and category are required.', 'danger')
            return render_template('complaints/submit.html', categories=CATEGORIES, priorities=PRIORITIES)
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = f"{uuid.uuid4().hex}.{ext}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                image_path = filename
        complaint = Complaint(
            ticket_id=generate_ticket_id(),
            title=title,
            description=description,
            category=category,
            priority=priority,
            location=location,
            is_anonymous=is_anonymous,
            language=lang,
            image_path=image_path,
            user_id=current_user.id,
            status='pending'
        )
        db.session.add(complaint)
        db.session.flush()
        update = ComplaintUpdate(
            complaint_id=complaint.id,
            updated_by_id=current_user.id,
            new_status='pending',
            message='Complaint submitted successfully. Our team will review it shortly.'
        )
        db.session.add(update)
        db.session.commit()
        flash(f'Complaint submitted! Your ticket ID is <strong>{complaint.ticket_id}</strong>', 'success')
        return redirect(url_for('complaints.detail', ticket_id=complaint.ticket_id))
    return render_template('complaints/submit.html', categories=CATEGORIES, priorities=PRIORITIES)

@complaints_bp.route('/my-complaints')
@login_required
def my_complaints():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    category_filter = request.args.get('category', '')
    search = request.args.get('search', '').strip()
    query = Complaint.query.filter_by(user_id=current_user.id)
    if status_filter:
        query = query.filter_by(status=status_filter)
    if category_filter:
        query = query.filter_by(category=category_filter)
    if search:
        query = query.filter(
            db.or_(
                Complaint.title.ilike(f'%{search}%'),
                Complaint.ticket_id.ilike(f'%{search}%'),
                Complaint.description.ilike(f'%{search}%')
            )
        )
    complaints = query.order_by(Complaint.created_at.desc()).paginate(page=page, per_page=10, error_out=False)
    return render_template('complaints/my_complaints.html',
        complaints=complaints,
        categories=CATEGORIES,
        status_filter=status_filter,
        category_filter=category_filter,
        search=search
    )

@complaints_bp.route('/detail/<ticket_id>')
@login_required
def detail(ticket_id):
    complaint = Complaint.query.filter_by(ticket_id=ticket_id).first_or_404()
    if not current_user.is_admin() and complaint.user_id != current_user.id:
        flash('You do not have permission to view this complaint.', 'danger')
        return redirect(url_for('complaints.my_complaints'))
    updates = complaint.updates.order_by(ComplaintUpdate.created_at.asc()).all()
    return render_template('complaints/detail.html', complaint=complaint, updates=updates)

@complaints_bp.route('/track', methods=['GET', 'POST'])
def track():
    complaint = None
    if request.method == 'POST':
        ticket_id = request.form.get('ticket_id', '').strip().upper()
        complaint = Complaint.query.filter_by(ticket_id=ticket_id).first()
        if not complaint:
            flash('No complaint found with that ticket ID.', 'danger')
    return render_template('complaints/track.html', complaint=complaint)

@complaints_bp.route('/uploads/<filename>')
@login_required
def uploaded_file(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)
