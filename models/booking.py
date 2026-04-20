"""Booking model for rental management."""
from datetime import datetime
from models.database import db


class Booking(db.Model):
    __tablename__ = 'bookings'
    
    id = db.Column(db.Integer, primary_key=True)
    booking_ref = db.Column(db.String(20), unique=True, nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    car_id = db.Column(db.Integer, db.ForeignKey('cars.id'), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    total_days = db.Column(db.Integer, nullable=False)
    price_per_day = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='confirmed')  # confirmed, active, completed, cancelled
    payment_status = db.Column(db.String(20), default='paid')  # paid, pending, refunded
    payment_method = db.Column(db.String(30), default='card')
    pickup_location = db.Column(db.String(200))
    drop_location = db.Column(db.String(200))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @staticmethod
    def generate_ref():
        """Generate unique booking reference."""
        import random, string
        return 'CR' + ''.join(random.choices(string.digits, k=8))
    
    def __repr__(self):
        return f'<Booking {self.booking_ref}>'
