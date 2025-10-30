# CarPool - Django Ride Sharing Platform

A comprehensive ride-sharing platform built with Django, featuring user authentication, ride management, booking system, and admin panel.

## Features

### Core Functionality
- **User Authentication**: Registration, login, logout, and profile management
- **Role-based System**: Users can be drivers, riders, or both
- **Ride Management**: Create, search, and manage ride offers
- **Booking System**: Request rides, accept/reject requests, and manage bookings
- **Admin Panel**: Complete Django admin interface for system management

### User Features
- **Create Ride Offers**: Drivers can post rides with details like date, time, locations, seats, and pricing
- **Search & Filter**: Find rides by location, date, and number of seats needed
- **Request System**: Passengers can request to join rides with messages
- **Booking Management**: View ride history, cancel bookings, and track requests
- **Dashboard**: Overview of rides offered, bookings made, and earnings

### Design & UI
- **Responsive Design**: Bootstrap 5 with mobile-first approach
- **Modern Interface**: Clean, professional design with intuitive navigation
- **Interactive Elements**: Hover effects, smooth transitions, and visual feedback
- **Status Indicators**: Color-coded badges for ride and booking statuses

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Set Up Custom User Model
```bash
python manage.py makemigrations accounts
```

### Step 3: Create Database Tables
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 4: Create Superuser (Admin)
```bash
python manage.py createsuperuser
```

### Step 5: Seed Sample Data (Optional)
```bash
python manage.py seed_data
```
This creates sample users (password: `password123`) and admin user (`admin`/`admin123`)

### Step 6: Collect Static Files
```bash
python manage.py collectstatic
```

### Step 7: Run Development Server
```bash
python manage.py runserver
```

The application will be available at: `http://127.0.0.1:8000`

## Project Structure

```
carpooling_project/
├── carpooling_project/          # Main project directory
│   ├── __init__.py
│   ├── settings.py              # Project settings
│   ├── urls.py                  # Main URL configuration
│   └── wsgi.py
├── accounts/                    # User management app
│   ├── models.py               # Custom User model
│   ├── views.py                # Authentication views
│   ├── forms.py                # User forms
│   └── urls.py                 # Account URLs
├── rides/                      # Ride management app
│   ├── models.py               # Ride, Request, Booking models
│   ├── views.py                # Ride-related views
│   ├── forms.py                # Ride forms
│   ├── urls.py                 # Ride URLs
│   ├── admin.py                # Admin configuration
│   └── management/commands/    # Management commands
│       └── seed_data.py        # Sample data generator
├── templates/                  # HTML templates
│   ├── base.html               # Base template
│   ├── home.html               # Homepage
│   ├── registration/           # Auth templates
│   ├── accounts/               # Account templates
│   └── rides/                  # Ride templates
├── static/css/                 # CSS files
│   └── style.css              # Custom styles
├── media/                      # User uploads
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Usage Guide

### For Drivers
1. **Create Account**: Sign up and select "Driver" or "Both" role
2. **Offer Ride**: Use "Offer a Ride" to post new rides
3. **Manage Requests**: Review and accept/reject passenger requests
4. **View Dashboard**: Monitor your rides and earnings

### For Passengers
1. **Create Account**: Sign up and select "Rider" or "Both" role
2. **Search Rides**: Use filters to find suitable rides
3. **Request Ride**: Send requests to drivers with optional messages
4. **Manage Bookings**: View and cancel your bookings as needed

### Admin Features
- Access admin panel at `/admin/`
- Manage all users, rides, requests, and bookings
- View system statistics and user activity
- Moderate content and handle disputes

## Models Overview

### User (Extended Django User)
- Custom fields: role, phone_number, profile_picture, verification status
- Supports driver, rider, or both roles

### Ride
- Route information (pickup/drop locations with coordinates)
- Schedule details (date, time)
- Capacity and pricing
- Car information and description
- Status tracking (active, completed, cancelled)

### RideRequest
- Links passengers to rides
- Tracks request status (pending, accepted, rejected)
- Includes passenger message and seat count

### Booking
- Confirmed ride bookings
- Payment tracking and booking history
- Status management for completed trips

## Email Configuration

The project is configured to display emails in the console during development. For production:

1. Update `settings.py` with SMTP settings:
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

## Security Features

- CSRF protection on all forms
- User authentication required for sensitive operations
- Input validation and sanitization
- Secure password handling
- Protection against common web vulnerabilities

## Customization

### Adding New Features
1. Create new views in appropriate app
2. Add URL patterns
3. Create/update templates
4. Update models if needed
5. Run migrations

### Styling Changes
- Edit `static/css/style.css`
- Templates use Bootstrap 5 classes
- Custom CSS for enhanced UI elements

## Deployment Considerations

1. **Environment Variables**: Use environment variables for sensitive settings
2. **Database**: Configure PostgreSQL or MySQL for production
3. **Static Files**: Use WhiteNoise or cloud storage for static files
4. **Security**: Update secret key and disable debug mode
5. **Email**: Configure proper SMTP settings
6. **Domain**: Update ALLOWED_HOSTS with your domain

## Troubleshooting

### Common Issues
1. **Migration Errors**: Delete db.sqlite3 and migrations, then remake them
2. **Static Files**: Run `collectstatic` and check STATIC_ROOT
3. **Template Errors**: Verify template paths in TEMPLATES setting
4. **Email Issues**: Check email backend configuration

### Development Tips
- Use Django Debug Toolbar for development
- Check Django logs for detailed error messages
- Use browser developer tools for frontend issues

## Support

For issues or questions:
1. Check the Django documentation
2. Review error logs in the console
3. Verify database migrations are up to date
4. Ensure all required packages are installed

## License

This project is open source and available under the MIT License.