from app import create_app
from models import db, Hotel, User
import bcrypt

app = create_app()

with app.app_context():
    # Create tables if they don't exist
    db.create_all()

    # Add an admin user if not exists
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', email='admin@example.com', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        print("Admin user created: admin@example.com / admin123")

    # Add a regular user if not exists
    user = User.query.filter_by(username='user').first()
    if not user:
        user = User(username='user', email='user@example.com', role='user')
        user.set_password('user123')
        db.session.add(user)
        print("Regular user created: user@example.com / user123")

    # Add some hotels if none exist
    if Hotel.query.count() == 0:
        hotels = [
            Hotel(name='Grand Hotel', location='New York', description='A luxury hotel in NYC'),
            Hotel(name='Beach Resort', location='Miami', description='A beautiful resort by the beach'),
            Hotel(name='Mountain Lodge', location='Aspen', description='Cozy lodge in the mountains')
        ]
        db.session.bulk_save_objects(hotels)
        print("Hotels added.")

    db.session.commit()
