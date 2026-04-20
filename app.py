"""
Car Rental Management System - Main Application
"""
import os
from flask import Flask
from models.database import db, login_manager
from models.user import User
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.customer import customer_bp
from routes.main import main_bp


def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = 'carrental-secret-key-2024-secure'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///carrental.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join('static', 'images', 'cars')
    app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max upload
    
    # Ensure upload directory exists
    os.makedirs(os.path.join(app.root_path, app.config['UPLOAD_FOLDER']), exist_ok=True)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(customer_bp, url_prefix='/customer')
    app.register_blueprint(main_bp)
    
    # Create tables and seed data
    with app.app_context():
        db.create_all()
        seed_data()
    
    return app


def seed_data():
    """Create default admin and sample cars if DB is empty."""
    from models.user import User
    from models.car import Car
    from werkzeug.security import generate_password_hash
    
    # Create admin
    if not User.query.filter_by(email='admin@carrental.com').first():
        admin = User(
            name='Admin User',
            email='admin@carrental.com',
            password=generate_password_hash('admin123'),
            role='admin',
            phone='9876543210'
        )
        db.session.add(admin)
    
    # Create demo customer
    if not User.query.filter_by(email='john@example.com').first():
        customer = User(
            name='John Doe',
            email='john@example.com',
            password=generate_password_hash('customer123'),
            role='customer',
            phone='9123456789'
        )
        db.session.add(customer)
    
    # Create sample cars if none exist
    if Car.query.count() == 0:
        cars = [
            Car(name='Toyota Camry', brand='Toyota', model='Camry', year=2023,
                car_type='Sedan', color='Pearl White', seats=5, fuel_type='Petrol',
                transmission='Automatic', price_per_day=2500,
                description='Comfortable mid-size sedan perfect for city drives and long trips.',
                image='camry.jpg', status='available', mileage=15),
            Car(name='Honda CR-V', brand='Honda', model='CR-V', year=2023,
                car_type='SUV', color='Lunar Silver', seats=7, fuel_type='Petrol',
                transmission='Automatic', price_per_day=3500,
                description='Spacious SUV with modern features and excellent fuel economy.',
                image='crv.jpg', status='available', mileage=14),
            Car(name='Maruti Swift', brand='Maruti', model='Swift', year=2022,
                car_type='Hatchback', color='Blazing Red', seats=5, fuel_type='Petrol',
                transmission='Manual', price_per_day=1200,
                description='Zippy hatchback ideal for city commutes and budget travelers.',
                image='swift.jpg', status='available', mileage=22),
            Car(name='BMW 3 Series', brand='BMW', model='3 Series', year=2023,
                car_type='Luxury', color='Sapphire Black', seats=5, fuel_type='Petrol',
                transmission='Automatic', price_per_day=7500,
                description='Premium luxury sedan with cutting-edge technology and performance.',
                image='bmw3.jpg', status='available', mileage=13),
            Car(name='Mahindra Thar', brand='Mahindra', model='Thar', year=2023,
                car_type='SUV', color='Galaxy Grey', seats=4, fuel_type='Diesel',
                transmission='Manual', price_per_day=4000,
                description='Rugged off-road SUV built for adventure and tough terrains.',
                image='thar.jpg', status='available', mileage=15),
            Car(name='Hyundai i20', brand='Hyundai', model='i20', year=2022,
                car_type='Hatchback', color='Typhoon Silver', seats=5, fuel_type='Petrol',
                transmission='Automatic', price_per_day=1500,
                description='Feature-rich premium hatchback with sporty styling.',
                image='i20.jpg', status='available', mileage=20),
        ]
        for car in cars:
            db.session.add(car)
    
    db.session.commit()


if __name__ == '__main__':
    app = create_app()
    print("\n" + "="*50)
    print("  🚗 Car Rental Management System")
    print("="*50)
    print("  URL: http://127.0.0.1:5000")
    print("  Admin:    admin@carrental.com / admin123")
    print("  Customer: john@example.com / customer123")
    print("="*50 + "\n")
    app.run(debug=True)
