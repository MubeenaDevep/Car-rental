"""Admin routes for car and booking management."""
import os
from datetime import datetime, timedelta
from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models.database import db
from models.car import Car
from models.booking import Booking
from models.user import User

admin_bp = Blueprint('admin', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    total_cars = Car.query.count()
    available_cars = Car.query.filter_by(status='available').count()
    total_bookings = Booking.query.count()
    active_bookings = Booking.query.filter(Booking.status.in_(['confirmed', 'active'])).count()
    total_customers = User.query.filter_by(role='customer').count()
    
    # Revenue
    completed = Booking.query.filter(Booking.status.in_(['confirmed', 'completed', 'active'])).all()
    total_revenue = sum(b.total_amount for b in completed)
    
    # This month revenue
    month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0)
    monthly = Booking.query.filter(
        Booking.created_at >= month_start,
        Booking.status.in_(['confirmed', 'completed', 'active'])
    ).all()
    monthly_revenue = sum(b.total_amount for b in monthly)
    
    # Recent bookings
    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(8).all()
    
    # Revenue last 7 days for chart
    revenue_data = []
    labels = []
    for i in range(6, -1, -1):
        day = datetime.utcnow() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day.replace(hour=23, minute=59, second=59)
        day_bookings = Booking.query.filter(
            Booking.created_at >= day_start,
            Booking.created_at <= day_end,
            Booking.status.in_(['confirmed', 'completed', 'active'])
        ).all()
        revenue_data.append(sum(b.total_amount for b in day_bookings))
        labels.append(day.strftime('%d %b'))
    
    return render_template('admin/dashboard.html',
                           total_cars=total_cars,
                           available_cars=available_cars,
                           total_bookings=total_bookings,
                           active_bookings=active_bookings,
                           total_customers=total_customers,
                           total_revenue=total_revenue,
                           monthly_revenue=monthly_revenue,
                           recent_bookings=recent_bookings,
                           revenue_data=revenue_data,
                           labels=labels)


@admin_bp.route('/cars')
@admin_required
def cars():
    all_cars = Car.query.order_by(Car.created_at.desc()).all()
    return render_template('admin/cars.html', cars=all_cars)


@admin_bp.route('/cars/add', methods=['GET', 'POST'])
@admin_required
def add_car():
    if request.method == 'POST':
        image_filename = 'default_car.jpg'
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                image_filename = secure_filename(file.filename)
                upload_path = os.path.join(current_app.root_path, 
                                           current_app.config['UPLOAD_FOLDER'])
                file.save(os.path.join(upload_path, image_filename))
        
        car = Car(
            name=request.form['name'],
            brand=request.form['brand'],
            model=request.form['model'],
            year=int(request.form['year']),
            car_type=request.form['car_type'],
            color=request.form.get('color', ''),
            seats=int(request.form.get('seats', 5)),
            fuel_type=request.form['fuel_type'],
            transmission=request.form['transmission'],
            price_per_day=float(request.form['price_per_day']),
            description=request.form.get('description', ''),
            image=image_filename,
            status=request.form.get('status', 'available'),
            mileage=float(request.form.get('mileage', 0))
        )
        db.session.add(car)
        db.session.commit()
        flash(f'Car "{car.name}" added successfully!', 'success')
        return redirect(url_for('admin.cars'))
    
    return render_template('admin/car_form.html', car=None, title='Add New Car')


@admin_bp.route('/cars/edit/<int:car_id>', methods=['GET', 'POST'])
@admin_required
def edit_car(car_id):
    car = Car.query.get_or_404(car_id)
    
    if request.method == 'POST':
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                image_filename = secure_filename(file.filename)
                upload_path = os.path.join(current_app.root_path,
                                           current_app.config['UPLOAD_FOLDER'])
                file.save(os.path.join(upload_path, image_filename))
                car.image = image_filename
        
        car.name = request.form['name']
        car.brand = request.form['brand']
        car.model = request.form['model']
        car.year = int(request.form['year'])
        car.car_type = request.form['car_type']
        car.color = request.form.get('color', '')
        car.seats = int(request.form.get('seats', 5))
        car.fuel_type = request.form['fuel_type']
        car.transmission = request.form['transmission']
        car.price_per_day = float(request.form['price_per_day'])
        car.description = request.form.get('description', '')
        car.status = request.form.get('status', 'available')
        car.mileage = float(request.form.get('mileage', 0))
        
        db.session.commit()
        flash(f'Car "{car.name}" updated!', 'success')
        return redirect(url_for('admin.cars'))
    
    return render_template('admin/car_form.html', car=car, title='Edit Car')


@admin_bp.route('/cars/delete/<int:car_id>', methods=['POST'])
@admin_required
def delete_car(car_id):
    car = Car.query.get_or_404(car_id)
    active = Booking.query.filter_by(car_id=car_id, status='active').first()
    if active:
        flash('Cannot delete: car has active bookings.', 'danger')
        return redirect(url_for('admin.cars'))
    db.session.delete(car)
    db.session.commit()
    flash('Car deleted successfully.', 'success')
    return redirect(url_for('admin.cars'))


@admin_bp.route('/bookings')
@admin_required
def bookings():
    status_filter = request.args.get('status', '')
    query = Booking.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    all_bookings = query.order_by(Booking.created_at.desc()).all()
    return render_template('admin/bookings.html', bookings=all_bookings, status_filter=status_filter)


@admin_bp.route('/bookings/update/<int:booking_id>', methods=['POST'])
@admin_required
def update_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    new_status = request.form.get('status')
    if new_status in ['confirmed', 'active', 'completed', 'cancelled']:
        booking.status = new_status
        # Update car availability
        if new_status == 'completed' or new_status == 'cancelled':
            booking.car.status = 'available'
        elif new_status == 'active':
            booking.car.status = 'rented'
        db.session.commit()
        flash(f'Booking {booking.booking_ref} updated to {new_status}.', 'success')
    return redirect(url_for('admin.bookings'))


@admin_bp.route('/customers')
@admin_required
def customers():
    all_customers = User.query.filter_by(role='customer').order_by(User.created_at.desc()).all()
    return render_template('admin/customers.html', customers=all_customers)


@admin_bp.route('/reports')
@admin_required
def reports():
    # Monthly revenue aggregation
    from sqlalchemy import func, extract
    monthly_data = db.session.query(
        extract('month', Booking.created_at).label('month'),
        extract('year', Booking.created_at).label('year'),
        func.sum(Booking.total_amount).label('revenue'),
        func.count(Booking.id).label('count')
    ).filter(Booking.status.in_(['confirmed', 'completed', 'active'])
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    # Car type bookings
    type_data = db.session.query(
        Car.car_type,
        func.count(Booking.id).label('count')
    ).join(Booking).group_by(Car.car_type).all()
    
    return render_template('admin/reports.html',
                           monthly_data=monthly_data,
                           type_data=type_data)


@admin_bp.route('/api/check-availability')
@admin_required
def check_availability_api():
    car_id = request.args.get('car_id', type=int)
    start = request.args.get('start')
    end = request.args.get('end')
    try:
        start_date = datetime.strptime(start, '%Y-%m-%d').date()
        end_date = datetime.strptime(end, '%Y-%m-%d').date()
        car = Car.query.get(car_id)
        if car:
            available = car.is_available_for_dates(start_date, end_date)
            return jsonify({'available': available})
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    return jsonify({'error': 'Invalid request'}), 400
