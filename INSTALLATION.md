# Traveloop Installation & Setup Guide

## System Requirements

- Python 3.9 or higher
- pip or poetry package manager
- Git
- Modern web browser (Chrome, Firefox, Safari, Edge)

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ODOO-Traveloop
```

### 2. Create Virtual Environment

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy example file
cp .env.example .env

# Edit .env with your settings
# On Windows:
notepad .env
# On macOS/Linux:
nano .env
```

**Required `.env` variables:**
```
SECRET_KEY=your-very-long-random-secret-key-here
SQLALCHEMY_DATABASE_URI=sqlite:///../instance/traveloop.db
FLASK_ENV=development
FLASK_DEBUG=True
```

### 5. Initialize Database

```bash
python
```

Then in Python shell:
```python
from app import create_app, db
app = create_app()
with app.app_context():
    db.create_all()
    print("✅ Database initialized successfully!")
exit()
```

### 6. Create .gitkeep for Uploads

```bash
touch app/static/uploads/.gitkeep
```

### 7. Run Development Server

```bash
python run.py
```

You should see:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

Visit `http://localhost:5000` in your browser!

## First Time Setup

### Create Test Account

1. Go to http://localhost:5000
2. Click "Sign Up"
3. Fill in details:
   - Username: `testuser`
   - Email: `test@example.com`
   - Password: `securepassword123`
4. Click "Create Account"

### Create Your First Trip

1. Click "Create New Trip" or go to `/trip/new`
2. Fill in:
   - Trip Title: "My First Trip"
   - Description: "Testing Traveloop"
   - Start Date: Today
   - End Date: Today + 7 days
3. Click "Create Trip & Add Stops"
4. Add your first stop:
   - City: "Paris"
   - Dates: Set arrival and departure
   - Budget: 500
5. Click "Add Stop"

## Development Workflow

### Running in Debug Mode

The app runs with auto-reload enabled. Changes to Python files will automatically restart the server.

### Database Migrations (Manual)

If you modify models:

```bash
# Reset database (development only)
rm instance/traveloop.db
python run.py
```

### Testing Routes

Use curl or Postman:

```bash
# Test API
curl http://localhost:5000/api/trips \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Trip"}'

# View budget
curl http://localhost:5000/api/trip/1/budget
```

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'flask'"

**Solution:**
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

### Issue: "Address already in use"

**Solution 1:** Change port in `run.py`:
```python
if __name__ == '__main__':
    app.run(debug=True, port=5001)
```

**Solution 2:** Kill existing process:
```bash
# On Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# On macOS/Linux:
lsof -ti:5000 | xargs kill -9
```

### Issue: "No such file or directory: '../instance/traveloop.db'"

**Solution:** Create instance folder:
```bash
mkdir instance
```

### Issue: "Secret key not set"

**Solution:** Set SECRET_KEY in `.env`:
```
SECRET_KEY=your-random-secret-key-here
```

### Issue: Login not working

**Solution:** Check browser cookies:
1. Open Developer Tools (F12)
2. Go to Application tab
3. Clear cookies for localhost
4. Try logging in again

## Deployment

### For Production

1. **Update `config.py`:**
```python
app = create_app('production')
```

2. **Use PostgreSQL instead of SQLite:**
```
SQLALCHEMY_DATABASE_URI=postgresql://user:password@localhost/traveloop
```

3. **Set strong SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

4. **Use production server** (Gunicorn):
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 run:app
```

5. **Use reverse proxy** (Nginx/Apache) for SSL and caching

## Performance Optimization

1. **Enable database indexes:**
```python
user_id = db.Column(db.Integer, db.ForeignKey('user.id'), index=True)
```

2. **Minify static assets** for production

3. **Use CDN** for Bootstrap and Font Awesome

4. **Cache responses** with appropriate headers

## Common Development Commands

```bash
# Activate virtual environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Install package
pip install package-name

# Freeze dependencies
pip freeze > requirements.txt

# Run tests (if available)
pytest

# Format code
black .

# Check code quality
flake8 .

# Deactivate virtual environment
deactivate
```

## File Structure Reference

```
ODOO-Traveloop/
├── app/                      # Main application package
│   ├── __init__.py          # App factory
│   ├── models.py            # SQLAlchemy models
│   ├── routes/              # Flask blueprints
│   │   ├── auth.py
│   │   ├── trips.py
│   │   └── api.py
│   ├── static/              # Static files
│   │   ├── css/
│   │   ├── js/
│   │   └── uploads/         # User files
│   └── templates/           # Jinja2 templates
│       ├── auth/
│       └── trips/
├── instance/                # Instance-specific files
├── .env.example             # Environment template
├── .gitignore              # Git ignore rules
├── config.py               # Configuration
├── requirements.txt        # Dependencies
├── run.py                  # Entry point
└── README.md              # Documentation
```

## Getting Help

1. **Check logs:** Terminal output shows detailed error messages
2. **Browser console:** F12 → Console tab for JavaScript errors
3. **Database issues:** Check `instance/traveloop.db` file exists
4. **API issues:** Use browser DevTools → Network tab to inspect requests

## Next Steps

After setup:

1. Read [README.md](README.md) for feature overview
2. Explore the API endpoints section
3. Customize colors/branding in `app/static/css/custom.css`
4. Add your own features and routes
5. Set up version control: `git init && git add .`

## Support

If you encounter issues:

1. Check this guide again
2. Search existing issues in repository
3. Create new issue with:
   - Python version: `python --version`
   - Error message (full traceback)
   - Steps to reproduce
   - Operating system

---

**Happy Trip Planning! ✈️🌍**
