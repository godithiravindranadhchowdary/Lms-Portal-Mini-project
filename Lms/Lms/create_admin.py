#!/usr/bin/env python
import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.contrib.auth.models import User
from lms.models import UserProfile

# Create superuser if it doesn't exist
if not User.objects.filter(username='admin').exists():
    admin_user = User.objects.create_superuser('admin', 'admin@lms.local', 'admin123')
    UserProfile.objects.create(user=admin_user, role='admin')
    print("✓ Admin user created successfully!")
    print("  Username: admin")
    print("  Password: admin123")
else:
    print("✓ Admin user already exists!")

# Create a test student if it doesn't exist
if not User.objects.filter(username='student1').exists():
    student_user = User.objects.create_user('student1', 'student1@lms.local', 'student123')
    student_user.first_name = 'John'
    student_user.last_name = 'Doe'
    student_user.save()
    UserProfile.objects.create(user=student_user, role='student')
    print("\n✓ Test student user created successfully!")
    print("  Username: student1")
    print("  Password: student123")
else:
    print("\n✓ Test student user already exists!")

print("\n" + "="*50)
print("LMS Setup Complete - You can now login!")
