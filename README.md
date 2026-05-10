# Traveloop - Travel Planning Application

A modern, intuitive travel planning application built with Flask, SQLAlchemy, and Bootstrap 5. Plan your trips, manage budgets, and collaborate with friends.

## Features

✨ **Core Features**
- Interactive itinerary builder with drag-and-drop
- Real-time budget tracking by location
- User authentication and trip sharing
- Responsive mobile-first design
- Trip templates and quick start guides

🎨 **Design**
- Modern minimalist UI with sky blue theme
- Smooth animations and transitions
- Accessible and semantic HTML
- Mobile-optimized responsive layout

🚀 **Technology Stack**
- **Backend**: Flask 3.1, SQLAlchemy 2.0
- **Frontend**: Bootstrap 5, Vanilla JavaScript, Chart.js
- **Database**: SQLite (development), PostgreSQL (production-ready)
- **Authentication**: Flask-Login with password hashing

## Quick Start

### Prerequisites
- Python 3.9+
- pip or poetry

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd ODOO-Traveloop
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Initialize database**
```bash
python
>>> from app import create_app, db
>>> app = create_app()
>>> with app.app_context():
...     db.create_all()
```

6. **Run development server**
```bash
python run.py
```

Visit `http://localhost:5000` in your browser.

## Project Structure

```
ODOO-Traveloop/
├── app/
│   ├── __init__.py              # App factory
│   ├── models.py                # Database models (User, Trip, Stop)
│   ├── routes/
│   │   ├── auth.py              # Authentication routes
│   │   ├── trips.py             # Trip management routes
│   │   └── api.py               # RESTful API endpoints
│   ├── static/
│   │   ├── css/
│   │   │   ├── style.css        # Design system & base styles
│   │   │   └── custom.css       # Component-specific styles
│   │   ├── js/
│   │   │   └── itinerary.js    # Interactive trip builder
│   │   └── uploads/             # User-uploaded files
│   └── templates/
│       ├── base.html            # Base template
│       ├── home.html            # Landing page
│       ├── dashboard.html       # User dashboard
│       ├── auth/
│       │   ├── login.html
│       │   └── signup.html
│       └── trips/
│           ├── create.html
│           ├── view.html
│           └── edit.html
├── config.py                    # Configuration
├── run.py                       # Entry point
├── requirements.txt             # Dependencies
└── instance/                    # Instance files (database, local config)
```

## API Endpoints

### Authentication
- `POST /auth/login` - User login
- `POST /auth/signup` - User registration
- `GET /auth/logout` - User logout

### Trips
- `GET /dashboard` - View all user trips
- `GET /trip/new` - Create new trip form
- `POST /trip/new` - Create new trip
- `GET /trip/<id>` - View trip details
- `GET /trip/<id>/edit` - Edit trip form
- `PUT /trip/<id>` - Update trip

### API (JSON)
- `POST /api/trips` - Create trip
- `GET /api/trips/<id>` - Get trip
- `PUT /api/trips/<id>` - Update trip
- `DELETE /api/trips/<id>` - Delete trip
- `GET /api/trip/<trip_id>/stops` - Get trip stops
- `POST /api/trip/<trip_id>/stops` - Add stop
- `PUT /api/trip/<trip_id>/stops/<stop_id>` - Update stop
- `DELETE /api/trip/<trip_id>/stops/<stop_id>` - Delete stop
- `GET /api/trip/<trip_id>/budget` - Get budget summary
- `GET /api/search/city/<query>` - Search cities

## Database Models

### User
```python
- id: Integer (Primary Key)
- username: String (unique)
- email: String (unique)
- password: String (hashed)
- created_at: DateTime
- trips: Relationship (Trip)
```

### Trip
```python
- id: Integer (Primary Key)
- title: String
- description: Text
- start_date: DateTime
- end_date: DateTime
- created_at: DateTime
- updated_at: DateTime
- user_id: ForeignKey (User)
- stops: Relationship (Stop)
```

### Stop
```python
- id: Integer (Primary Key)
- city_name: String
- arrival_date: DateTime
- departure_date: DateTime
- budget: Float
- notes: Text
- created_at: DateTime
- updated_at: DateTime
- trip_id: ForeignKey (Trip)
```

## Features Breakdown

### Itinerary Builder (`itinerary.js`)
- ✅ Drag-and-drop stop ordering
- ✅ Add/edit/delete stops
- ✅ Date range visualization
- ✅ Budget tracking per stop
- ✅ Notes and checklist integration
- ✅ Real-time unsaved changes warning
- ✅ Export to JSON
- ✅ Activity management

### Budget Tracking
- ✅ Per-stop budget allocation
- ✅ Real-time budget visualization (Chart.js)
- ✅ Budget breakdown by destination
- ✅ Remaining budget calculation
- ✅ Budget summary dashboard

### User Authentication
- ✅ Secure password hashing (werkzeug)
- ✅ Remember me functionality
- ✅ Session management
- ✅ Protected routes with @login_required

## Configuration

### Development
```python
SECRET_KEY = 'dev-key-for-traveloop'
DEBUG = True
SQLALCHEMY_TRACK_MODIFICATIONS = False
```

### Production
Set proper `SECRET_KEY` and use PostgreSQL:
```python
SQLALCHEMY_DATABASE_URI = 'postgresql://user:password@localhost/traveloop'
```

## Common Tasks

### Create a new API endpoint
```python
# In app/routes/api.py
@api_bp.route('/endpoint/<param>', methods=['GET', 'POST'])
@login_required
def endpoint_handler(param):
    # Your code here
    return jsonify({'data': result})
```

### Add a new database model
```python
# In app/models.py
class NewModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    # Add columns
    
    def to_dict(self):
        return {
            'id': self.id,
            # Add fields
        }
```

### Style new component
```css
/* In app/static/css/custom.css */
.new-component {
  background: var(--bg-card);
  border-radius: var(--border-radius-md);
  box-shadow: var(--shadow-sm);
}
```

## Troubleshooting

### Database issues
```bash
# Reset database
rm instance/traveloop.db
python run.py
```

### Port already in use
```bash
# Change port in run.py
app.run(debug=True, port=5001)
```

### Import errors
```bash
# Reinstall dependencies
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

## Contributing

1. Create a feature branch: `git checkout -b feature/amazing-feature`
2. Make your changes and test locally
3. Commit with clear messages: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## Performance Optimization

- ✅ Index database queries on user_id and trip_id
- ✅ Lazy load relationships
- ✅ Cache static assets
- ✅ Minify CSS and JavaScript in production
- ✅ Use CDN for third-party libraries

## Security Considerations

- ✅ Password hashing with werkzeug
- ✅ CSRF protection with Flask-Login
- ✅ SQL injection prevention with SQLAlchemy ORM
- ✅ XSS prevention with template escaping
- ✅ Secure cookies configuration
- ✅ Authorization checks on all endpoints

## Future Enhancements

- [ ] Collaborative trip planning (real-time)
- [ ] Integration with travel APIs (flights, hotels)
- [ ] Mobile native apps (React Native)
- [ ] Advanced budget analytics
- [ ] Photo gallery per stop
- [ ] Weather integration
- [ ] Currency conversion
- [ ] Trip recommendations based on ML

## License

MIT License - See LICENSE file for details

## Support

For issues and feature requests, please visit the issues page or contact support@traveloop.com

---

**Made with ❤️ for travelers**
