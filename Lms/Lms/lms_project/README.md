cd # Django LMS (Learning Management System)

A comprehensive Learning Management System built with Django that includes features for students, instructors, and administrators.

## Features

### 🎓 Student Features
- User registration and authentication
- Browse and enroll in courses
- View course content and lessons
- Track learning progress
- Submit assignments
- View grades and feedback
- Access course announcements
- Personal profile management

### 👨‍🏫 Instructor Features
- Create and manage courses
- Create lessons and learning modules
- Create and manage assignments
- Grade student submissions
- View student progress
- Make announcements
- Track course statistics

### 🔐 Admin Features
- System administration dashboard
- User management
- Course management
- Monitor enrollments
- View system statistics
- Access Django admin panel

## Project Structure

```
lms_project/
├── lms/                          # Main app
│   ├── migrations/               # Database migrations
│   ├── static/
│   │   └── css/
│   │       └── style.css         # Custom styles
│   ├── templates/                # HTML templates
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── student_dashboard.html
│   │   ├── admin_dashboard.html
│   │   ├── course_list.html
│   │   ├── course_detail.html
│   │   ├── lesson_view.html
│   │   ├── assignment_list.html
│   │   ├── assignment_detail.html
│   │   └── profile.html
│   ├── admin.py                  # Admin configuration
│   ├── apps.py
│   ├── forms.py                  # Django forms
│   ├── models.py                 # Database models
│   ├── urls.py                   # App URL patterns
│   └── views.py                  # View functions
├── lms_project/                  # Project settings
│   ├── settings.py               # Django settings
│   ├── urls.py                   # Project URL patterns
│   └── wsgi.py
├── manage.py                     # Django management script
└── requirements.txt              # Python dependencies
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Instructions

1. **Clone or download the project**
   ```bash
   cd lms_project
   ```

2. **Create a virtual environment** (Optional but recommended)
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser (admin)**
   ```bash
   python manage.py createsuperuser
   ```
   You'll be prompted to enter:
   - Username
   - Email
   - Password
   - Password confirmation

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```
   The application will be available at: `http://127.0.0.1:8000/`

## Usage

### Accessing the Application

**Home Page / Dashboard**: `http://localhost:8000/dashboard/`

**Login**: `http://localhost:8000/login/`

**Register**: `http://localhost:8000/register/`

**Admin Panel**: `http://localhost:8000/admin/`

### User Roles

#### Student
1. Register for an account
2. Browse available courses
3. Enroll in courses
4. View lessons and course content
5. Submit assignments
6. View grades

#### Instructor
1. Log in to account (need admin to set role to 'instructor')
2. Create and manage courses
3. Add lessons to courses
4. Create assignments
5. Grade student submissions
6. View student progress

#### Admin
1. Access admin dashboard at `/admin/`
2. Manage users and their roles
3. Manage courses
4. View system statistics

## Database Models

### UserProfile
Extends Django User model with additional fields:
- Role (Student, Instructor, Admin)
- Bio, Avatar, Phone, Date of Birth

### Course
- Title, Description, Category
- Instructor, Status (Draft, Published, Archived)
- Thumbnail, Start/End Dates
- Max Students

### Lesson
- Title, Description, Content
- Video URL, Order
- Associated with Course

### Enrollment
- Links Students to Courses
- Tracks Progress Percentage
- Status (Enrolled, Completed, Dropped)

### Assignment
- Title, Description, Due Date
- Total Marks, Status
- Associated with Course

### Submission
- Student Answer/Code
- Submission File Upload
- Marks Obtained, Feedback
- Status (Submitted, Graded)

### LessonProgress
- Tracks which lessons students have completed
- Completion timestamp

### Announcement
- Course announcements
- Created by instructor
- Timestamp

## Available URLs

### Authentication
- `/login/` - User login
- `/register/` - User registration
- `/logout/` - User logout

### Dashboard & Profile
- `/dashboard/` - User dashboard (role-based)
- `/profile/` - User profile

### Courses
- `/courses/` - List all courses
- `/course/<id>/` - View course details
- `/course/<id>/enroll/` - Enroll in course

### Lessons
- `/lesson/<id>/` - View lesson content

### Assignments
- `/assignments/` - List student's assignments
- `/assignment/<id>/` - View and submit assignment

## Settings Configuration

Key settings in `lms_project/settings.py`:

```python
# Login redirect settings
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Static and Media files
STATIC_URL = '/static/'
MEDIA_URL = '/media/'
```

## Creating Test Data

To create test data like courses, lessons, and assignments:

1. Access Django admin: `http://localhost:8000/admin/`
2. Log in with the superuser account you created
3. Use the admin interface to create:
   - Courses
   - Lessons
   - Assignments
   - User Profiles

## Customization

### Changing Branding
Edit `lms/templates/base.html` to change:
- Site name/logo
- Navigation menu items
- Footer content

### Styling
Modify `lms/static/css/style.css` for custom colors and styles

### Adding Features
To add new features:
1. Create models in `lms/models.py`
2. Create forms in `lms/forms.py`
3. Create views in `lms/views.py`
4. Add URLs in `lms/urls.py`
5. Create templates in `lms/templates/`
6. Run migrations: `python manage.py migrate`

## Troubleshooting

### Port Already in Use
If port 8000 is in use, run:
```bash
python manage.py runserver 8080
```

### Migration Issues
Reset migrations:
```bash
python manage.py migrate lms zero
python manage.py migrate
```

### Static Files Not Loading
Collect static files:
```bash
python manage.py collectstatic --noinput
```

## Security Notes

⚠️ **Before deploying to production:**

1. Change `SECRET_KEY` in settings.py
2. Set `DEBUG = False`
3. Update `ALLOWED_HOSTS` with your domain
4. Use a production database (PostgreSQL recommended)
5. Configure proper email settings for notifications
6. Enable HTTPS
7. Set up proper user permissions and access controls

## Requirements

- Django==4.2.0
- Pillow==10.0.0
- python-decouple==3.8

## Future Enhancements

- Email notifications
- Quizzes and auto-grading
- Discussion forums
- Certificate generation
- Video conferencing integration
- Mobile app
- Payment integration
- Analytics and reporting

## Support

For issues or questions about the LMS, please refer to the [Django Documentation](https://docs.djangoproject.com/).

## License

This project is open source and available for educational use.

---

**Happy Learning! 🎓**
