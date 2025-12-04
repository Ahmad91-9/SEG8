# Ventixe Event Management System

A complete Flask-based web application for managing university events, student registrations, bookings, tickets, and administrative operations.

## Features

- **Authentication System**: Student registration, login, admin login with role-based access control
- **Public Pages**: Landing page, events grid/list, event details, gallery, feedback form
- **Student Portal**: Profile, bookings, tickets, feedback submission
- **Admin Dashboard**: Event management, bookings management, calendar, tickets, invoices, financial dashboard, student management
- **API Endpoints**: RESTful APIs for async data loading
- **Performance Optimizations**: Caching, connection pooling, async loading
- **Security**: Bcrypt password hashing, secure sessions, input validation

## Technology Stack

- **Backend**: Flask 3.0.0
- **Database**: MongoDB (PyMongo 4.6.1)
- **Authentication**: Flask-Bcrypt 1.0.1
- **Frontend**: Jinja2 templates, Vanilla JavaScript, Custom CSS

## Installation

1. **Clone the repository**
   ```bash
   cd EMS_Website_UOS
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

4. **Set up MongoDB**
   - Install MongoDB and start the service
   - MongoDB should be running on `localhost:27017` by default

5. **Configure environment variables**
   - Copy `.env.example` to `.env` (create if needed)
   - Set your `SECRET_KEY` and MongoDB connection details

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Access the application**
   - Open your browser and navigate to `http://localhost:5000`

## Environment Variables

Create a `.env` file with the following variables:

```bash
SECRET_KEY=your-secret-key-here
VENTIXE_SECRET_KEY=your-secret-key-here
VENTIXE_COOKIE_SECURE=0  # 1 for HTTPS, 0 for HTTP

MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_URI=mongodb://localhost:27017/
MONGODB_DATABASE=ventixe_events
DATABASE_TYPE=mongodb
```

## Project Structure

```
project_root/
├── app.py                          # Main Flask application
├── config.py                       # Configuration settings
├── requirements.txt                # Python dependencies
├── database_service.py             # Database abstraction layer
├── mongodb_service.py              # MongoDB service implementation
├── email_service.py                # Email sending service
├── verification_service.py         # Email verification service
├── template_helpers.py             # Template rendering helpers
├── bcrypt_helper.py                # Bcrypt initialization
│
├── utils/
│   ├── __init__.py
│   ├── db_wrapper.py              # Database wrapper with timeouts
│   ├── cache_helper.py            # Caching utilities
│   ├── error_handler.py           # Error handling decorators
│   ├── pagination.py              # Pagination utilities
│   ├── async_loader.py            # Async data loading
│   ├── auth_decorators.py         # Authentication decorators
│   └── validators.py              # Input validation
│
├── blueprints/
│   ├── __init__.py
│   ├── auth.py                    # Authentication routes
│   ├── pages.py                   # Page routes
│   └── api.py                     # API endpoints
│
├── static/
│   ├── css/
│   │   ├── base.css              # Base styles
│   │   ├── theme.css             # Theme/color scheme
│   │   ├── responsive.css        # Responsive design
│   │   ├── animations.css        # CSS animations
│   │   └── performance.css       # Performance optimizations
│   └── js/
│       ├── main.js              # Main JavaScript
│       ├── auth.js              # Authentication logic
│       ├── dashboard.js         # Dashboard functionality
│       ├── events.js            # Event-related JS
│       ├── forms.js             # Form handling
│       ├── navigation.js        # Navigation logic
│       └── fetch-helper.js     # Fetch API helpers
│
└── templates/
    ├── layout.html                # Base layout template
    ├── auth/                      # Authentication templates
    ├── components/                # Reusable components
    ├── errors/                    # Error pages
    └── pages/                     # Page templates
```

## Usage

### Student Registration
1. Navigate to `/auth/register`
2. Fill in all required fields
3. Submit the form
4. Login at `/auth/login`

### Admin Access
1. Navigate to `/auth/admin/login`
2. Login with admin credentials
3. Access admin dashboard at `/admin/dashboard`

### Event Management
- **View Events**: `/events` (grid view) or `/events/list` (list view)
- **Event Details**: `/events/<event_id>`
- **Register**: Click "Register for Event" on event details page (requires login)

### Student Portal
- **Profile**: `/student/profile`
- **Bookings**: `/student/bookings`
- **Tickets**: `/student/tickets`
- **Feedback**: `/student/feedback`

### Admin Portal
- **Dashboard**: `/admin/dashboard`
- **Events**: `/admin/events/manage`
- **Bookings**: `/admin/bookings`
- **Calendar**: `/admin/calendar`
- **Tickets**: `/admin/tickets`
- **Financial**: `/admin/financial`
- **Students**: `/admin/students`

## API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `GET /api/auth/current-user` - Get current user
- `POST /api/auth/verify-token` - Verify session token

### Data
- `GET /api/landing/stats` - Landing page statistics
- `GET /api/admin/dashboard/data` - Admin dashboard data
- `GET /api/student/profile/data` - Student profile data
- `POST /api/feedback` - Submit feedback

## Database Collections

- `users` - User accounts
- `students` - Student profiles
- `events` - Event data
- `bookings` - Event registrations
- `tickets` - Ticket records
- `feedback` - Feedback submissions
- `messages` - Admin messages
- `invoices` - Invoice records
- `locations` - Location/venue data

## Security Features

- Bcrypt password hashing (cost factor 12)
- Secure session cookies (HTTP-only, SameSite)
- Input validation and sanitization
- Role-based access control (RBAC)
- Safe URL redirect validation

## Performance Optimizations

- In-memory caching with 10-minute TTL
- MongoDB connection pooling
- Query timeouts and result limiting
- Async data loading via AJAX
- Database indexes for fast lookups

## Development

To run in development mode:

```bash
export FLASK_ENV=development
python app.py
```

## Production Deployment

1. Set `VENTIXE_COOKIE_SECURE=1` for HTTPS
2. Use a strong `SECRET_KEY`
3. Configure proper MongoDB connection
4. Set up proper SMTP for email service
5. Enable production error logging

## License

This project is created for educational purposes.

## Support

For issues or questions, please refer to the project documentation or contact the development team.

