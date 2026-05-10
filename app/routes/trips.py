from flask import Blueprint, render_template
from flask_login import login_required, current_user

trips = Blueprint('trips', __name__)

@trips.route('/')
def home():
    """Display home page"""
    return render_template('home.html')

@trips.route('/dashboard')
@login_required
def dashboard():
    from app.models import Trip
    from datetime import datetime
    
    user_trips = Trip.query.filter_by(user_id=current_user.id).all()  # renamed
    
    total_stops = sum(len(trip.stops) for trip in user_trips)
    total_budget = sum(
        sum(stop.budget for stop in trip.stops) 
        for trip in user_trips
    )
    upcoming_trips = sum(
        1 for trip in user_trips
        if trip.start_date and trip.start_date > datetime.now()
    )
    
    return render_template(
        'dashboard.html',
        trips=user_trips,
        total_stops=total_stops,
        total_budget=total_budget,
        upcoming_trips=upcoming_trips,
        now=datetime.now()
    )

@trips.route('/trip/new', methods=['GET', 'POST'])
@login_required
def create_trip():
    """Create a new trip"""
    from app.models import Trip
    from datetime import datetime
    from app import db
    from flask import request, redirect, url_for, flash
    
    if request.method == 'POST':
        try:
            trip = Trip(
                title=request.form.get('title', 'Untitled Trip'),
                description=request.form.get('description', ''),
                start_date=datetime.fromisoformat(request.form.get('start_date')) if request.form.get('start_date') else None,
                end_date=datetime.fromisoformat(request.form.get('end_date')) if request.form.get('end_date') else None,
                user_id=current_user.id
            )
            db.session.add(trip)
            db.session.commit()
            
            flash('Trip created successfully!', 'success')
            return redirect(url_for('trips.view_trip', trip_id=trip.id))
        except Exception as e:
            flash('Error creating trip', 'error')
            return redirect(url_for('trips.create_trip'))
    
    return render_template('trips/create.html')

@trips.route('/trip/<int:trip_id>')
@login_required
def view_trip(trip_id):
    """View a specific trip"""
    from app.models import Trip
    from flask import flash, redirect, url_for
    
    trip = Trip.query.get_or_404(trip_id)
    
    # Verify ownership
    if trip.user_id != current_user.id:
        flash('You do not have permission to view this trip', 'error')
        return redirect(url_for('trips.dashboard'))
    
    return render_template('trips/view.html', trip=trip)

@trips.route('/trip/<int:trip_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_trip(trip_id):
    """Edit a trip"""
    from app.models import Trip
    from datetime import datetime
    from app import db
    from flask import request, redirect, url_for, flash
    
    trip = Trip.query.get_or_404(trip_id)
    
    if trip.user_id != current_user.id:
        flash('You do not have permission to edit this trip', 'error')
        return redirect(url_for('trips.dashboard'))
    
    if request.method == 'POST':
        trip.title = request.form.get('title', trip.title)
        trip.description = request.form.get('description', trip.description)
        
        if request.form.get('start_date'):
            trip.start_date = datetime.fromisoformat(request.form.get('start_date'))
        if request.form.get('end_date'):
            trip.end_date = datetime.fromisoformat(request.form.get('end_date'))
        
        db.session.commit()
        flash('Trip updated successfully!', 'success')
        return redirect(url_for('trips.view_trip', trip_id=trip.id))
    
    return render_template('trips/edit.html', trip=trip)