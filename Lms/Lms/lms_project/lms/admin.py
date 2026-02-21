from django.contrib import admin
from django.contrib.admin import AdminSite
from lms.models import (
    UserProfile, Course, Lesson, Enrollment, LessonProgress,
    Assignment, Submission, Announcement
)


# ========== CUSTOM ADMIN SITE ==========
class LMSAdminSite(AdminSite):
    site_header = "📚 LMS Management Dashboard"
    site_title = "LMS Admin Portal"
    index_title = "Welcome to Learning Management System Administration"
    

admin.site = LMSAdminSite(name='lms_admin')


# ========== USER MANAGEMENT ==========
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('username_display', 'role', 'get_email', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('user__username', 'user__email', 'user__first_name')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('👤 Basic Information', {
            'fields': ('user', 'role')
        }),
        ('📝 Profile Details', {
            'fields': ('bio', 'avatar', 'phone', 'date_of_birth')
        }),
        ('⏰ Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def username_display(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username
    username_display.short_description = "User Name"
    
    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = "Email"


# ========== COURSE MANAGEMENT ==========
class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1
    fields = ('title', 'order', 'created_at')
    readonly_fields = ('created_at',)


class AnnouncementInline(admin.TabularInline):
    model = Announcement
    extra = 1
    fields = ('title', 'created_by')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor_name', 'status_badge', 'student_count', 'start_date')
    list_filter = ('status', 'start_date', 'created_at')
    search_fields = ('title', 'description', 'instructor__username')
    readonly_fields = ('created_at', 'updated_at', 'enrollment_count')
    inlines = [LessonInline, AnnouncementInline]
    
    fieldsets = (
        ('📖 Course Information', {
            'fields': ('title', 'description', 'category', 'instructor')
        }),
        ('🎯 Course Settings', {
            'fields': ('status', 'thumbnail', 'max_students', 'enrollment_count')
        }),
        ('📅 Schedule', {
            'fields': ('start_date', 'end_date')
        }),
        ('⏰ Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def instructor_name(self, obj):
        return f"{obj.instructor.first_name} {obj.instructor.last_name}".strip() or obj.instructor.username
    instructor_name.short_description = "Instructor"
    
    def status_badge(self, obj):
        colors = {'published': '✅', 'draft': '📝', 'archived': '🗄️'}
        return f"{colors.get(obj.status, '❓')} {obj.get_status_display()}"
    status_badge.short_description = "Status"
    
    def student_count(self, obj):
        return obj.enrollments.filter(status='enrolled').count()
    student_count.short_description = "Active Students"
    
    def enrollment_count(self, obj):
        return obj.enrollments.count()
    enrollment_count.short_description = "Total Enrollments"


# ========== LESSON MANAGEMENT ==========
@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('lesson_title', 'course_name', 'order', 'completion_rate', 'created_at')
    list_filter = ('course', 'created_at')
    search_fields = ('title', 'course__title', 'description')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('course', 'order')
    
    fieldsets = (
        ('📚 Lesson Details', {
            'fields': ('course', 'title', 'description', 'order')
        }),
        ('📝 Content', {
            'fields': ('content', 'video_url')
        }),
        ('⏰ Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def lesson_title(self, obj):
        return f"Lesson {obj.order}: {obj.title}"
    lesson_title.short_description = "Lesson"
    
    def course_name(self, obj):
        return obj.course.title
    course_name.short_description = "Course"
    
    def completion_rate(self, obj):
        total = obj.progress.count()
        completed = obj.progress.filter(is_completed=True).count()
        if total > 0:
            rate = (completed / total) * 100
            return f"{completed}/{total} ({rate:.0f}%)"
        return "No attempts"
    completion_rate.short_description = "Completion Rate"


# ========== ENROLLMENT MANAGEMENT ==========
@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'course_title', 'status_display', 'progress_bar', 'enrolled_date')
    list_filter = ('status', 'enrolled_date', 'course')
    search_fields = ('student__username', 'course__title', 'student__email')
    readonly_fields = ('enrolled_date', 'completed_date')
    
    fieldsets = (
        ('👤 Student & Course', {
            'fields': ('student', 'course')
        }),
        ('📊 Status & Progress', {
            'fields': ('status', 'progress_percentage')
        }),
        ('📅 Dates', {
            'fields': ('enrolled_date', 'completed_date')
        }),
    )
    
    def student_name(self, obj):
        return obj.student.get_full_name() or obj.student.username
    student_name.short_description = "Student"
    
    def course_title(self, obj):
        return obj.course.title
    course_title.short_description = "Course"
    
    def status_display(self, obj):
        icons = {'enrolled': '📚', 'completed': '✅', 'dropped': '❌'}
        return f"{icons.get(obj.status, '❓')} {obj.get_status_display()}"
    status_display.short_description = "Status"
    
    def progress_bar(self, obj):
        return f"▓{'░' * (100 - obj.progress_percentage)} {obj.progress_percentage}%"
    progress_bar.short_description = "Progress"


# ========== LESSON PROGRESS TRACKING ==========
@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'lesson_title', 'completion_status', 'first_accessed')
    list_filter = ('is_completed', 'first_accessed', 'lesson__course')
    search_fields = ('student__username', 'lesson__title')
    readonly_fields = ('first_accessed',)
    
    fieldsets = (
        ('👤 Student & Lesson', {
            'fields': ('student', 'lesson')
        }),
        ('✅ Progress', {
            'fields': ('is_completed', 'completed_at')
        }),
        ('📅 Access', {
            'fields': ('first_accessed',),
            'classes': ('collapse',)
        }),
    )
    
    def student_name(self, obj):
        return obj.student.get_full_name() or obj.student.username
    student_name.short_description = "Student"
    
    def lesson_title(self, obj):
        return obj.lesson.title
    lesson_title.short_description = "Lesson"
    
    def completion_status(self, obj):
        return "✅ Completed" if obj.is_completed else "⏳ In Progress"
    completion_status.short_description = "Status"


# ========== ASSIGNMENT & SUBMISSION ==========
@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course_name', 'due_date', 'submission_count', 'status_display')
    list_filter = ('status', 'due_date', 'course')
    search_fields = ('title', 'description', 'course__title')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('✏️ Assignment Details', {
            'fields': ('course', 'title', 'description')
        }),
        ('📊 Grading', {
            'fields': ('total_marks', 'status')
        }),
        ('📅 Timeline', {
            'fields': ('due_date',)
        }),
        ('⏰ Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def course_name(self, obj):
        return obj.course.title
    course_name.short_description = "Course"
    
    def submission_count(self, obj):
        total = obj.submission_set.all().count()
        graded = obj.submission_set.filter(status__in=['graded', 'reviewed']).count()
        return f"{graded}/{total}"
    submission_count.short_description = "Submissions (Graded/Total)"
    
    def status_display(self, obj):
        return f"{'🔒' if obj.status == 'closed' else '🔓'} {obj.get_status_display()}"
    status_display.short_description = "Status"


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'assignment_title', 'grading_status', 'marks_obtained', 'submitted_at')
    list_filter = ('status', 'submitted_at', 'assignment__course')
    search_fields = ('student__username', 'assignment__title')
    readonly_fields = ('submitted_at',)
    
    fieldsets = (
        ('👤 Student & Assignment', {
            'fields': ('student', 'assignment')
        }),
        ('📝 Submission', {
            'fields': ('submission_text', 'submission_file')
        }),
        ('📊 Grading', {
            'fields': ('status', 'marks_obtained', 'feedback')
        }),
        ('📅 Date', {
            'fields': ('submitted_at',),
            'classes': ('collapse',)
        }),
    )
    
    def student_name(self, obj):
        return obj.student.get_full_name() or obj.student.username
    student_name.short_description = "Student"
    
    def assignment_title(self, obj):
        return obj.assignment.title
    assignment_title.short_description = "Assignment"
    
    def grading_status(self, obj):
        icons = {'submitted': '⏳', 'graded': '✅', 'reviewed': '👀'}
        return f"{icons.get(obj.status, '❓')} {obj.get_status_display()}"
    grading_status.short_description = "Status"


# ========== ANNOUNCEMENTS ==========
@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'course_name', 'created_by_name', 'created_at')
    list_filter = ('created_at', 'course')
    search_fields = ('title', 'content', 'course__title')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('📢 Announcement', {
            'fields': ('course', 'title', 'content')
        }),
        ('👤 Creator', {
            'fields': ('created_by',)
        }),
        ('⏰ Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def course_name(self, obj):
        return obj.course.title
    course_name.short_description = "Course"
    
    def created_by_name(self, obj):
        return obj.created_by.get_full_name() or obj.created_by.username
    created_by_name.short_description = "Posted By"
