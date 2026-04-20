"""Customer routes for browsing, booking, and managing rentals."""
from datetime import datetime, date
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, make_response
from flask_login import login_required, current_user
from models.database import db
from models.car import Car
from models.booking import Booking

customer_bp = Blueprint('customer', __name__)


def customer_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@customer_bp.route('/dashboard')
@login_required
def dashboard():
    # Redirect admins
    if current_user.is_admin():
        return redirect(url_for('admin.dashboard'))
    
    bookings = Booking.query.filter_by(customer_id=current_user.id)\
                            .order_by(Booking.created_at.desc()).all()
    active = [b for b in bookings if b.status in ('confirmed', 'active')]
    completed = [b for b in bookings if b.status == 'completed']
    total_spent = sum(b.total_amount for b in bookings if b.status != 'cancelled')
    
    return render_template('customer/dashboard.html',
                           bookings=bookings[:5],
                           active_count=len(active),
                           completed_count=len(completed),
                           total_spent=total_spent,
                           total_bookings=len(bookings))


@customer_bp.route('/book/<int:car_id>', methods=['GET', 'POST'])
@login_required
def book_car(car_id):
    car = Car.query.get_or_404(car_id)
    
    if car.status != 'available':
        flash('This car is currently not available for booking.', 'warning')
        return redirect(url_for('main.browse_cars'))
    
    if request.method == 'POST':
        start_str = request.form.get('start_date')
        end_str = request.form.get('end_date')
        pickup = request.form.get('pickup_location', '').strip()
        drop = request.form.get('drop_location', '').strip()
        payment_method = request.form.get('payment_method', 'card')
        notes = request.form.get('notes', '')
        
        # Validate dates
        try:
            start_date = datetime.strptime(start_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            flash('Invalid date format. Please select valid dates.', 'danger')
            return render_template('customer/book_car.html', car=car)
        
        today = date.today()
        if start_date < today:
            flash('Start date cannot be in the past.', 'danger')
            return render_template('customer/book_car.html', car=car)
        
        if end_date <= start_date:
            flash('End date must be after start date.', 'danger')
            return render_template('customer/book_car.html', car=car)
        
        # Check double-booking
        if not car.is_available_for_dates(start_date, end_date):
            flash('Car is already booked for the selected dates. Please choose different dates.', 'danger')
            return render_template('customer/book_car.html', car=car)
        
        total_days = (end_date - start_date).days
        total_amount = total_days * car.price_per_day
        
        booking = Booking(
            booking_ref=Booking.generate_ref(),
            customer_id=current_user.id,
            car_id=car.id,
            start_date=start_date,
            end_date=end_date,
            total_days=total_days,
            price_per_day=car.price_per_day,
            total_amount=total_amount,
            status='confirmed',
            payment_status='paid',
            payment_method=payment_method,
            pickup_location=pickup,
            drop_location=drop,
            notes=notes
        )
        db.session.add(booking)
        db.session.commit()
        
        flash(f'Booking confirmed! Reference: {booking.booking_ref}', 'success')
        return redirect(url_for('customer.booking_detail', booking_id=booking.id))
    
    today_str = date.today().isoformat()
    return render_template('customer/book_car.html', car=car, today=today_str)


@customer_bp.route('/bookings')
@login_required
def my_bookings():
    status_filter = request.args.get('status', '')
    query = Booking.query.filter_by(customer_id=current_user.id)
    if status_filter:
        query = query.filter_by(status=status_filter)
    bookings = query.order_by(Booking.created_at.desc()).all()
    return render_template('customer/my_bookings.html', bookings=bookings, status_filter=status_filter)


@customer_bp.route('/booking/<int:booking_id>')
@login_required
def booking_detail(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.customer_id != current_user.id and not current_user.is_admin():
        flash('Access denied.', 'danger')
        return redirect(url_for('customer.dashboard'))
    return render_template('customer/booking_detail.html', booking=booking)


@customer_bp.route('/booking/<int:booking_id>/cancel', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.customer_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('customer.my_bookings'))
    
    if booking.status in ('confirmed',):
        booking.status = 'cancelled'
        booking.car.status = 'available'
        db.session.commit()
        flash('Booking cancelled successfully.', 'info')
    else:
        flash('This booking cannot be cancelled.', 'warning')
    
    return redirect(url_for('customer.my_bookings'))


@customer_bp.route('/api/calculate-cost')
@login_required
def calculate_cost():
    car_id = request.args.get('car_id', type=int)
    start = request.args.get('start')
    end = request.args.get('end')
    try:
        start_date = datetime.strptime(start, '%Y-%m-%d').date()
        end_date = datetime.strptime(end, '%Y-%m-%d').date()
        if end_date <= start_date:
            return jsonify({'error': 'End date must be after start date'}), 400
        car = Car.query.get(car_id)
        if not car:
            return jsonify({'error': 'Car not found'}), 404
        total_days = (end_date - start_date).days
        total = total_days * car.price_per_day
        available = car.is_available_for_dates(start_date, end_date)
        return jsonify({
            'days': total_days,
            'price_per_day': car.price_per_day,
            'total': total,
            'available': available
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@customer_bp.route('/booking/<int:booking_id>/invoice')
@login_required
def download_invoice(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.customer_id != current_user.id and not current_user.is_admin():
        flash('Access denied.', 'danger')
        return redirect(url_for('customer.dashboard'))
    
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        import io
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=72)
        styles = getSampleStyleSheet()
        story = []
        
        title_style = ParagraphStyle('Title', parent=styles['Title'],
                                     fontSize=24, textColor=colors.HexColor('#1a1a2e'))
        story.append(Paragraph('🚗 Car Rental Invoice', title_style))
        story.append(Spacer(1, 20))
        
        data = [
            ['Booking Reference', booking.booking_ref],
            ['Customer', booking.customer.name],
            ['Email', booking.customer.email],
            ['Car', f'{booking.car.name} ({booking.car.year})'],
            ['Type', booking.car.car_type],
            ['Pick-up Date', str(booking.start_date)],
            ['Return Date', str(booking.end_date)],
            ['Total Days', str(booking.total_days)],
            ['Price/Day', f'₹{booking.price_per_day:,.0f}'],
            ['Total Amount', f'₹{booking.total_amount:,.0f}'],
            ['Payment', booking.payment_method.upper()],
            ['Status', booking.status.upper()],
        ]
        
        table = Table(data, colWidths=[2.5*inch, 3.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#f0f4ff')),
            ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 11),
            ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, colors.HexColor('#f8f9ff')]),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#dde3f0')),
            ('PADDING', (0,0), (-1,-1), 10),
        ]))
        story.append(table)
        story.append(Spacer(1, 30))
        story.append(Paragraph('<i>Thank you for choosing CarRental! Drive safe.</i>', styles['Normal']))
        
        doc.build(story)
        buffer.seek(0)
        
        response = make_response(buffer.read())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=invoice_{booking.booking_ref}.pdf'
        return response
    except ImportError:
        flash('PDF generation not available. Please install reportlab.', 'warning')
        return redirect(url_for('customer.booking_detail', booking_id=booking_id))
