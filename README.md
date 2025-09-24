# Ground Research Platform

A Django-based web application for field researchers to collect, submit, and analyze research data with location tracking, photo uploads, and administrative dashboards.

## Features

### For Researchers
- **User Registration & Authentication**: Secure account creation and login system
- **Research Entry Management**: Create, view, edit, and manage research entries
- **Data Collection**: Submit entries with:
  - Research category selection
  - Location descriptions
  - Optional GPS coordinates (latitude/longitude)
  - Detailed research notes
  - Photo uploads
  - Collection date tracking
- **Personal Dashboard**: View and manage your own research entries

### For Administrators
- **Admin Dashboard**: Analytics and visualizations including:
  - Entry statistics by category (bar chart)
  - Research activity timeline (line chart)
  - Top contributor analysis (pie chart)
- **Entry Management**: View, filter, and export all research entries
- **Data Export**: CSV export functionality with filtering options
- **Category Management**: Add and manage research categories via Django admin

## Technology Stack

- **Backend**: Django 4.2.7 with Python 3.9+
- **Database**: SQLite (development) / PostgreSQL (production ready)
- **Frontend**: Bootstrap 5, Chart.js for visualizations
- **File Handling**: Pillow for image processing
- **Authentication**: Django's built-in authentication system

## Installation & Setup

1. **Clone and navigate to the project**:
   ```bash
   cd ground_research
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run database migrations**:
   ```bash
   python manage.py migrate
   ```

4. **Create a superuser account**:
   ```bash
   python manage.py createsuperuser
   ```

5. **Load sample data** (optional):
   ```bash
   python manage.py populate_sample_data
   ```

6. **Start the development server**:
   ```bash
   python manage.py runserver
   ```

7. **Access the application**:
   - Main application: http://127.0.0.1:8000/
   - Django admin: http://127.0.0.1:8000/admin/

## Sample Accounts

After running `populate_sample_data`, you can use these test accounts:

**Researchers**:
- Username: `researcher1`, Password: `password123`
- Username: `researcher2`, Password: `password123`
- Username: `researcher3`, Password: `password123`

**Admin**: Use the superuser account you created

## Project Structure

```
ground_research/
├── ground_research/          # Django project settings
├── research/                 # Main application
│   ├── models.py            # Data models (ResearchCategory, ResearchEntry)
│   ├── views.py             # View logic for all pages
│   ├── forms.py             # Form definitions and validation
│   ├── urls.py              # URL routing
│   ├── admin.py             # Django admin configuration
│   ├── templates/           # HTML templates
│   └── management/          # Custom management commands
├── media/                   # User uploaded files
├── staticfiles/             # Collected static files
└── requirements.txt         # Python dependencies
```

## Key Features Implemented

### ✅ Completed Tasks (1-5)

1. **Django Project Setup**: Complete project structure with PostgreSQL-ready configuration
2. **Data Models**: ResearchCategory and ResearchEntry models with validation and indexing
3. **Authentication System**: User registration, login/logout, role-based permissions
4. **Research Entry Forms**: Complete CRUD operations with file upload and GPS validation
5. **Researcher Views**: Personal entry management with pagination and filtering

### 🚧 Core Functionality Ready

- **Admin Dashboard**: Analytics with Chart.js visualizations
- **Admin Entry Management**: Filtering, searching, and CSV export
- **File Upload System**: Image handling with validation and preview
- **Responsive Design**: Bootstrap-based mobile-friendly interface
- **Security**: CSRF protection, input validation, secure file uploads

## Database Schema

### ResearchCategory
- `name`: Unique category name
- `description`: Optional category description
- `is_active`: Enable/disable categories
- `created_at`: Timestamp

### ResearchEntry
- `researcher`: Foreign key to User
- `category`: Foreign key to ResearchCategory
- `location`: Text description of location
- `latitude/longitude`: Optional GPS coordinates
- `notes`: Research notes (minimum 10 characters)
- `photo`: Optional image upload
- `date_collected`: Date of data collection
- `created_at/updated_at`: Timestamps

## API Endpoints

- `/` - Entry list (researcher dashboard)
- `/login/` - User login
- `/signup/` - User registration
- `/entry/new/` - Create new entry
- `/entry/<id>/` - View entry details
- `/entry/<id>/edit/` - Edit entry
- `/admin-dashboard/` - Admin analytics dashboard
- `/admin-entries/` - Admin entry management
- `/export-csv/` - CSV export

## Security Features

- CSRF protection on all forms
- User authentication and authorization
- File upload validation (type and size)
- Input sanitization and validation
- Secure password requirements
- Session management

## Future Enhancements

The platform is designed to be extensible. Potential additions include:

- PostgreSQL integration for production
- Advanced GIS mapping features
- Real-time collaboration tools
- Mobile app development
- API endpoints for external integrations
- Advanced analytics and reporting
- Bulk data import/export
- Email notifications
- Advanced search and filtering

## Development Notes

This implementation follows Django best practices including:
- Model-View-Template (MVT) architecture
- Class-based views for consistency
- Form validation at multiple levels
- Database indexing for performance
- Responsive template design
- Comprehensive error handling
- Security-first approach

The codebase is well-documented and follows PEP 8 style guidelines for maintainability and collaboration.