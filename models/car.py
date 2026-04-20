"""Car model for vehicle management."""
from datetime import datetime
from models.database import db


class Car(db.Model):
    __tablename__ = 'cars'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    brand = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(50), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    car_type = db.Column(db.String(30), nullable=False)  # Sedan, SUV, Hatchback, Luxury
    color = db.Column(db.String(30))
    seats = db.Column(db.Integer, default=5)
    fuel_type = db.Column(db.String(20))   # Petrol, Diesel, Electric, Hybrid
    transmission = db.Column(db.String(20))  # Manual, Automatic
    price_per_day = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text)
    image = db.Column(db.String(200), default='default_car.jpg')
    status = db.Column(db.String(20), default='available')  # available, rented, maintenance
    mileage = db.Column(db.Float)  # km per litre
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    bookings = db.relationship('Booking', backref='car', lazy=True)
    
    def is_available_for_dates(self, start_date, end_date):
        """Check if car is available for the given date range."""
        from models.booking import Booking
        conflicting = Booking.query.filter(
            Booking.car_id == self.id,
            Booking.status.in_(['confirmed', 'active']),
            Booking.start_date < end_date,
            Booking.end_date > start_date
        ).first()
        return conflicting is None
    
    def __repr__(self):
        return f'<Car {self.name} ({self.year})>'
