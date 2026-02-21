from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from lms.models import (
    Course, Enrollment, Lesson, LessonProgress, Assignment, 
    Submission, Announcement, UserProfile
)
from lms.forms import (
    UserRegistrationForm, UserLoginForm, UserProfileForm, 
    CourseForm, LessonForm, AssignmentForm, SubmissionForm
)


@require_http_methods(["GET", "POST"])
def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create user profile
            UserProfile.objects.create(user=user, role='student')
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'register.html', {'form': form})


@require_http_methods(["GET", "POST"])
def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    
    return render(request, 'login.html', {'form': form})


@login_required(login_url='login')
def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


@login_required(login_url='login')
def dashboard(request):
    """Student dashboard"""
    user = request.user
    
    # Get user role
    try:
        profile = user.profile
        user_role = profile.role
    except UserProfile.DoesNotExist:
        UserProfile.objects.create(user=user, role='student')
        user_role = 'student'
    
    # Different dashboards based on role
    if user_role == 'admin' or user.is_staff:
        return admin_dashboard(request)
    elif user_role == 'instructor':
        return instructor_dashboard(request)
    else:
        return student_dashboard(request)


def student_dashboard(request):
    """Student dashboard with enrolled courses"""
    user = request.user
    enrollments = Enrollment.objects.filter(student=user).select_related('course')
    
    # Get statistics
    total_courses = enrollments.count()
    completed_courses = enrollments.filter(status='completed').count()
    active_courses = enrollments.filter(status='enrolled').count()
    
    # Get pending assignments
    pending_assignments = Assignment.objects.filter(
        course__enrollments__student=user,
        course__enrollments__status='enrolled'
    ).exclude(
        submissions__student=user,
        submissions__status='graded'
    ).distinct()
    
    # Get recent announcements
    announcements = Announcement.objects.filter(
        course__enrollments__student=user
    ).order_by('-created_at')[:5]
    
    context = {
        'enrollments': enrollments,
        'total_courses': total_courses,
        'completed_courses': completed_courses,
        'active_courses': active_courses,
        'pending_assignments': pending_assignments,
        'announcements': announcements,
    }
    
    return render(request, 'student_dashboard.html', context)


def instructor_dashboard(request):
    """Instructor dashboard with their courses"""
    user = request.user
    courses = Course.objects.filter(instructor=user)
    
    # Get statistics
    total_courses = courses.count()
    total_students = Enrollment.objects.filter(course__instructor=user).count()
    total_assignments = Assignment.objects.filter(course__instructor=user).count()
    pending_grading = Submission.objects.filter(
        assignment__course__instructor=user,
        status='submitted'
    ).count()
    
    context = {
        'courses': courses,
        'total_courses': total_courses,
        'total_students': total_students,
        'total_assignments': total_assignments,
        'pending_grading': pending_grading,
    }
    
    return render(request, 'instructor_dashboard.html', context)


def admin_dashboard(request):
    """Admin dashboard with system statistics"""
    if not request.user.is_staff and not request.user.profile.role == 'admin':
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')
    
    # Get statistics
    total_users = User.objects.count()
    total_courses = Course.objects.count()
    total_enrollments = Enrollment.objects.count()
    total_assignments = Assignment.objects.count()
    
    # Get recent activities
    recent_enrollments = Enrollment.objects.select_related('student', 'course').order_by('-enrolled_date')[:10]
    recent_courses = Course.objects.order_by('-created_at')[:10]
    
    context = {
        'total_users': total_users,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'total_assignments': total_assignments,
        'recent_enrollments': recent_enrollments,
        'recent_courses': recent_courses,
    }
    
    return render(request, 'admin_dashboard.html', context)


def get_course_icon(course_title):
    """Get icon class for course based on title"""
    title_upper = course_title.upper()
    if 'NETWORK' in title_upper:
        return 'fa-network-wired'
    elif 'DATA' in title_upper and 'STRUCTURE' in title_upper:
        return 'fa-sitemap'
    elif 'WEB' in title_upper:
        return 'fa-code'
    elif 'DATABASE' in title_upper or 'DBMS' in title_upper:
        return 'fa-database'
    elif 'OPERATING' in title_upper or 'OS' in title_upper:
        return 'fa-microchip'
    else:
        return 'fa-book'


@login_required(login_url='login')
def course_list(request):
    """List all published courses"""
    courses = Course.objects.filter(status='published')
    
    # Search functionality
    query = request.GET.get('q')
    if query:
        courses = courses.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )
    
    # Get user enrollments for display
    user_enrollments = Enrollment.objects.filter(student=request.user).values_list('course_id', flat=True)
    
    # Add icon to each course
    course_list_with_icons = []
    for course in courses:
        course.icon = get_course_icon(course.title)
        course_list_with_icons.append(course)
    
    context = {
        'courses': course_list_with_icons,
        'user_enrollments': user_enrollments,
        'query': query,
    }
    
    return render(request, 'course_list.html', context)


@login_required(login_url='login')
def course_detail(request, course_id):
    """Course detail view"""
    course = get_object_or_404(Course, id=course_id, status='published')
    
    # Check if user is enrolled
    enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
    lessons = Lesson.objects.filter(course=course).order_by('order')
    assignments = Assignment.objects.filter(course=course).exclude(status='draft')
    announcements = Announcement.objects.filter(course=course).order_by('-created_at')
    
    # Get lesson progress if enrolled
    lesson_progress = {}
    if enrollment:
        progress_objs = LessonProgress.objects.filter(student=request.user, lesson__course=course)
        lesson_progress = {p.lesson_id: p for p in progress_objs}
    
    # Add icon to course
    course.icon = get_course_icon(course.title)
    
    context = {
        'course': course,
        'enrollment': enrollment,
        'lessons': lessons,
        'assignments': assignments,
        'announcements': announcements,
        'lesson_progress': lesson_progress,
    }
    
    return render(request, 'course_detail.html', context)


@login_required(login_url='login')
def enroll_course(request, course_id):
    """Enroll student in course"""
    course = get_object_or_404(Course, id=course_id)
    
    # Check if already enrolled
    if Enrollment.objects.filter(student=request.user, course=course).exists():
        messages.warning(request, 'You are already enrolled in this course.')
        return redirect('course_detail', course_id=course_id)
    
    # Check if course is full
    current_enrollments = Enrollment.objects.filter(course=course).count()
    if current_enrollments >= course.max_students:
        messages.error(request, 'This course is full.')
        return redirect('course_detail', course_id=course_id)
    
    # Create enrollment
    enrollment = Enrollment.objects.create(student=request.user, course=course)
    messages.success(request, f'You have been enrolled in {course.title}.')
    
    return redirect('course_detail', course_id=course_id)


@login_required(login_url='login')
def lesson_view(request, lesson_id):
    """View lesson content"""
    lesson = get_object_or_404(Lesson, id=lesson_id)
    course = lesson.course
    
    # Check if user is enrolled in the course
    enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
    if not enrollment:
        messages.error(request, 'You must be enrolled in this course to view this lesson.')
        return redirect('course_detail', course_id=course.id)
    
    # Get or create lesson progress
    progress, created = LessonProgress.objects.get_or_create(
        student=request.user,
        lesson=lesson
    )
    
    # Mark as completed if not already
    if not progress.is_completed and request.method == 'POST':
        progress.is_completed = True
        progress.completed_at = timezone.now()
        progress.save()
        
        # Update enrollment progress
        completed_lessons = LessonProgress.objects.filter(
            student=request.user,
            lesson__course=course,
            is_completed=True
        ).count()
        
        total_lessons = Lesson.objects.filter(course=course).count()
        progress_percentage = int((completed_lessons / total_lessons) * 100) if total_lessons > 0 else 0
        
        enrollment.progress_percentage = progress_percentage
        enrollment.save()
        
        messages.success(request, 'Lesson marked as completed!')
    
    # Get other lessons in course
    other_lessons = Lesson.objects.filter(course=course).exclude(id=lesson_id).order_by('order')
    
    context = {
        'lesson': lesson,
        'course': course,
        'progress': progress,
        'other_lessons': other_lessons,
    }
    
    return render(request, 'lesson_view.html', context)


@login_required(login_url='login')
@login_required(login_url='login')
def assignment_list(request):
    """List assignments for enrolled courses"""
    assignments = Assignment.objects.filter(
        course__enrollments__student=request.user,
        status='published'
    ).distinct().order_by('-due_date')
    
    # Separate by status
    pending = []
    submitted = []
    graded = []
    
    for assignment in assignments:
        submission = assignment.submissions.filter(student=request.user).first()
        if not submission:
            pending.append(assignment)
        elif submission.status == 'graded':
            graded.append({
                'assignment': assignment,
                'submission': submission
            })
        else:
            submitted.append({
                'assignment': assignment,
                'submission': submission
            })
    
    context = {
        'assignments': assignments,
        'pending': pending,
        'submitted': submitted,
        'graded': graded,
    }
    
    return render(request, 'assignment_list.html', context)


@login_required(login_url='login')
def assignment_detail(request, assignment_id):
    """View assignment and submit"""
    assignment = get_object_or_404(Assignment, id=assignment_id)
    course = assignment.course
    
    # Check enrollment
    enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
    if not enrollment:
        messages.error(request, 'You must be enrolled in this course.')
        return redirect('course_list')
    
    # Get existing submission
    submission = Submission.objects.filter(student=request.user, assignment=assignment).first()
    
    if request.method == 'POST':
        if submission:
            form = SubmissionForm(request.POST, request.FILES, instance=submission)
        else:
            form = SubmissionForm(request.POST, request.FILES)
        
        if form.is_valid():
            submission = form.save(commit=False)
            submission.student = request.user
            submission.assignment = assignment
            submission.status = 'submitted'
            submission.save()
            messages.success(request, 'Assignment submitted successfully!')
            return redirect('assignment_detail', assignment_id=assignment_id)
    else:
        if submission:
            form = SubmissionForm(instance=submission)
        else:
            form = SubmissionForm()
    
    context = {
        'assignment': assignment,
        'course': course,
        'submission': submission,
        'form': form,
    }
    
    return render(request, 'assignment_detail.html', context)


@login_required(login_url='login')
def profile(request):
    """User profile view"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)
    
    context = {
        'profile': profile,
        'form': form,
    }
    
    return render(request, 'profile.html', context)


def home(request):
    """Home page view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    else:
        return redirect('login')


from django.utils import timezone
