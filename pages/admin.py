from django.contrib import admin
from django.utils.html import format_html
from .models import Department, AdminUser, Supervisor, Student, Project, File, Semester,Notification

# Department Admin
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('dep_id', 'dep_name','admin')
    search_fields = ('dep_id', 'dep_name','admin')


# AdminUser Admin
@admin.register(AdminUser)
class AdminUserAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'username', 'full_name', 'email', 'gender', 'birthdate',  'user_type')
    list_filter = ('gender',  'user_type')
    search_fields = ('username', 'full_name', 'email')


@admin.register(Supervisor)
class SupervisorAdmin(admin.ModelAdmin):
    list_display = (
        'user_id', 'username', 'full_name', 'email', 'gender',
        'birthdate', 'department', 'user_type', 'image_tag'
    )
    list_filter = ('gender', 'department', 'user_type')
    search_fields = ('username', 'full_name', 'email')

    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit:cover; border-radius: 4px;" />', obj.image.url)
        return "-"
    image_tag.short_description = 'Image'
# Student Admin
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'username', 'full_name', 'email', 'gender', 'birthdate', 'department', 'user_type', 'supervisor', 'project')
    list_filter = ('gender', 'department', 'user_type', 'supervisor')
    search_fields = ('username', 'full_name', 'email')


# Project Admin

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        'project_id',
        'project_title',
        'semester',
        'tech_used_type',
        'grade',
        'supervisor',
        'department',
        'approved',
        'list_files', 
    )
    list_editable = ('approved',)
    list_filter = ('approved', 'tech_used_type', 'grade', 'semester', 'department')
    search_fields = ('project_id', 'project_title')

    def list_files(self, obj):
        files = obj.files.all()
        if files:
            links = []
            for f in files:
                if f.file:
                    link = f'<a href="{f.file.url}" target="_blank">{f.file.name.split("/")[-1]}</a>'
                    links.append(link)
            return format_html("<br>".join(links))
        return "No Files"
    list_files.short_description = 'Files'

    def save_model(self, request, obj, form, change):
        if change:
            old_obj = Project.objects.get(pk=obj.pk)
            if old_obj.approved != obj.approved:
                if obj.supervisor:
                    Notification.objects.create(
                        user=obj.supervisor,
                        message=f"Project  status '{obj.project_title}' changed  to {obj.get_approved_display()}."
                    )
        super().save_model(request, obj, form, change)



# File Admin
@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    list_display = ('project', 'file_link')
    search_fields = ('project__project_title',)

    def file_link(self, obj):
        if obj.file:
            return format_html('<a href="{}" target="_blank">فتح الملف</a>', obj.file.url)
        return "No file"
    file_link.short_description = 'File'


# Semester Admin
@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ('year', 'term_display')
    list_filter = ('year', 'term')
    search_fields = ('year',)

    def term_display(self, obj):
        return obj.get_term_display()
    term_display.short_description = 'semester'

