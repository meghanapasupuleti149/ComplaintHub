from app import create_app, db
from app.models.user import User
from app.models.complaint import Complaint
from werkzeug.security import generate_password_hash
import os

app = create_app()

def seed_db():
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(email='admin@complainthub.com').first():
            admin = User(
                username='admin',
                email='admin@complainthub.com',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                full_name='System Administrator',
                phone='9999999999'
            )
            db.session.add(admin)
        if not User.query.filter_by(email='user@complainthub.com').first():
            user = User(
                username='demouser',
                email='user@complainthub.com',
                password_hash=generate_password_hash('user123'),
                role='user',
                full_name='Demo User',
                phone='8888888888'
            )
            db.session.add(user)
        db.session.commit()
        print("Database seeded successfully!")
        print("Admin login: admin@complainthub.com / admin123")
        print("User login:  user@complainthub.com / user123")

if __name__ == '__main__':
    seed_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
