"""Main public routes."""
from flask import Blueprint, render_template, request
from models.car import Car

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    featured_cars = Car.query.filter_by(status='available').limit(6).all()
    total_cars = Car.query.count()
    available_cars = Car.query.filter_by(status='available').count()
    return render_template('main/index.html', 
                           cars=featured_cars,
                           total_cars=total_cars,
                           available_cars=available_cars)


@main_bp.route('/cars')
def browse_cars():
    car_type = request.args.get('type', '')
    fuel = request.args.get('fuel', '')
    transmission = request.args.get('transmission', '')
    min_price = request.args.get('min_price', 0, type=float)
    max_price = request.args.get('max_price', 99999, type=float)
    sort = request.args.get('sort', 'price_asc')
    search = request.args.get('search', '')
    
    query = Car.query.filter_by(status='available')
    
    if car_type:
        query = query.filter(Car.car_type == car_type)
    if fuel:
        query = query.filter(Car.fuel_type == fuel)
    if transmission:
        query = query.filter(Car.transmission == transmission)
    if search:
        query = query.filter(
            (Car.name.ilike(f'%{search}%')) | 
            (Car.brand.ilike(f'%{search}%'))
        )
    query = query.filter(Car.price_per_day >= min_price, Car.price_per_day <= max_price)
    
    if sort == 'price_asc':
        query = query.order_by(Car.price_per_day.asc())
    elif sort == 'price_desc':
        query = query.order_by(Car.price_per_day.desc())
    elif sort == 'newest':
        query = query.order_by(Car.year.desc())
    
    cars = query.all()
    car_types = db.session.query(Car.car_type).distinct().all()
    
    return render_template('main/browse.html', cars=cars, 
                           car_types=[t[0] for t in car_types],
                           filters={'type': car_type, 'fuel': fuel, 
                                    'transmission': transmission, 'sort': sort,
                                    'search': search})


@main_bp.route('/car/<int:car_id>')
def car_detail(car_id):
    car = Car.query.get_or_404(car_id)
    return render_template('main/car_detail.html', car=car)


# Import db for browse_cars
from models.database import db
