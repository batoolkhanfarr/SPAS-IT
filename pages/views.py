from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.core.paginator import Paginator
from django.db.models import Count
from .models import Project, Student, Supervisor, AdminUser, Semester, Department, File
from .services.similarity.similarity import SimilarityService
from .services.search_service import SearchService

def edit_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    supervisor = get_object_or_404(Supervisor, username=request.session.get('username'))
    
    if supervisor != project.supervisor:
        messages.error(request, "You don't have permission to edit this project.")
        return redirect('my_project')
    
    project_students = Student.objects.filter(project=project)
    project_files = File.objects.filter(project=project)
    available_students = Student.objects.filter(project__isnull=True, supervisor=supervisor)
    semesters = Semester.objects.all().order_by('-year', '-term')  
    if request.method == 'POST':
       
        project.project_title = request.POST.get('project_title', project.project_title)
        project.abstract = request.POST.get('abstract', project.abstract)
        project.tech_used_type = request.POST.get('tech_used_type', project.tech_used_type)
        project.grade = request.POST.get('grade', project.grade)

        semester_id = request.POST.get('semester_id')
        if semester_id:
            try:
                semester = Semester.objects.get(id=semester_id)
                project.semester = semester
            except Semester.DoesNotExist:
                pass

        project.save()

       
        deleted_file_ids = request.POST.get('deletedFileIDs', '')
        deleted_file_ids_list = deleted_file_ids.split(',') if deleted_file_ids else []
        for fid in deleted_file_ids_list:
            try:
                f = File.objects.get(id=fid, project=project)
                f.file.delete(save=False)
                f.delete()
            except File.DoesNotExist:
                pass
        
       
        posted_student_usernames = request.POST.getlist('student_usernames[]')
        current_student_usernames = set(project_students.values_list('username', flat=True))
        posted_student_usernames_set = set(posted_student_usernames)

        removed_student_usernames = current_student_usernames - posted_student_usernames_set
        if removed_student_usernames:
            Student.objects.filter(username__in=removed_student_usernames).update(project=None)

        added_student_usernames = posted_student_usernames_set - current_student_usernames
        if added_student_usernames:
            Student.objects.filter(username__in=added_student_usernames).update(project=project)

        new_files = request.FILES.getlist('new_files')
        for f in new_files:
            if not File.objects.filter(project=project, file__icontains=f.name).exists():
                File.objects.create(project=project, file=f)

        messages.success(request, "Project updated successfully.")
        return redirect('my_project')
    

    return render(request, 'pages/editproject.html', {
        'project': project,
        'project_students': project_students,
        'project_files': project_files,
        'available_students': available_students,
        'semesters': semesters,  
        'supervisor': supervisor,
    })



def index(request):
    return render(request, 'pages/index.html')



def check_similarity(request):
    username = request.session.get('username')
    if not username:
        messages.error(request, "You must be logged in.")
        return redirect('login')

    notifications = []
    

    if Student.objects.filter(username=username).exists():
        user = Student.objects.get(username=username)
        user_type = 'student'
    elif Supervisor.objects.filter(username=username).exists():
        user = Supervisor.objects.get(username=username)
        user_type = 'supervisor'
        notifications = user.notifications.filter(is_read=False).order_by('-created_at')
    elif AdminUser.objects.filter(username=username).exists():
        user = AdminUser.objects.get(username=username)
        user_type = 'admin'
    else:
        messages.error(request, "You must be logged in.")
        return redirect('login')

    if request.method == "POST" and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            user_input = request.POST.get('abstractInput', '').strip()
            if not user_input:
                return JsonResponse({"error": "Please enter a project abstract."}, status=400)

            similarity_checker = SimilarityService()
            matched_projects = similarity_checker.find_similar_projects(user_input)

            project_results = []

            for project in matched_projects:
                project_details = project.get('metadata', {})
                project_id = project.get("id")

                full_abstract = project_details.get("abstract", "No abstract available")
                short_abstract = ' '.join(full_abstract.split()[:30]) + '...' if len(full_abstract.split()) > 30 else full_abstract

                project_results.append({
                    "id": project_id,
                    "title": project_details.get("project_title", "Untitled Project"),
                    "abstract_truncated": short_abstract,     
                    "similarity": round(project.get("score", 0) * 100, 2),  
                    "abstract": full_abstract,
                })

            return JsonResponse({
                "submitted_text": user_input,
                "similar_projects": project_results or [],
                "message": "No similar projects found." if not project_results else ""
            })

        except Exception as error:
            return JsonResponse({
                "error": "An error occurred while checking similarity.",
                "details": str(error)
            }, status=500)

    return render(request, 'pages/similarity_check.html', {
        'similar_projects': [],
        'query_text': "",
        'exclude_style' : True,
        'notifications' : notifications,
        'user_type': user_type

    })










def my_view(request):
    username = request.session.get('username')

    user_type = None
    if Student.objects.filter(username=username).exists():
        user_type = 'student'
    elif Supervisor.objects.filter(username=username).exists():
        user_type = 'supervisor'
    elif AdminUser.objects.filter(username=username).exists():
        user_type = 'admin'

    context = {
        'user_type': user_type,

      
    }

    return render(request, 'pages/header.html', context)


from django.db.models import Count

COLOR_MAP = {
    'web': '#007bff',
    'mobile': '#ffc107',
    'ai': '#dc3545',
    'cybersecurity': '#17a2b8',
    'datascience': '#28a745',
    'game': '#6f42c1',
    'other': '#343a40',
}

TECH_LABELS = dict(Project.TECH_CHOICES)

def build_tech_stats(tech_counts, total):
    return [
        {
            'label': TECH_LABELS.get(item['tech_used_type'], item['tech_used_type']),
            'count': item['count'],
            'percentage': round((item['count'] / total) * 100),
            'color': COLOR_MAP.get(item['tech_used_type'], '#007bff'),
        }
        for item in tech_counts
    ]
from django.db.models import Count

def my_projects(request):
    notifications = []
    username = request.session.get('username')
    if Student.objects.filter(username=username).exists():
        user_type = 'student'
        user = Student.objects.get(username=username)
    elif Supervisor.objects.filter(username=username).exists():
        user_type = 'supervisor'
        user = Supervisor.objects.get(username=username)
        notifications = user.notifications.filter(is_read=False).order_by('-created_at')

    elif AdminUser.objects.filter(username=username).exists():
        user = Supervisor.objects.get(username=username)
        user_type = 'admin'
    else:
        messages.error(request, "You must be logged in.")
        return redirect('login')

    supervisor = get_object_or_404(Supervisor, username=username)
    projects = Project.objects.filter(supervisor=supervisor)


    tech_counts = (
        projects
        .values('tech_used_type')
        .annotate(count=Count('tech_used_type'))
    )
    total = sum(item['count'] for item in tech_counts) or 1
    tech_stats = build_tech_stats(tech_counts, total)


    all_projects = Project.objects.all()
    all_tech_counts = (
        all_projects
        .values('tech_used_type')
        .annotate(count=Count('tech_used_type'))
    )
    all_total = sum(item['count'] for item in all_tech_counts) or 1
    all_tech_stats = build_tech_stats(all_tech_counts, all_total)

    context = {
        'username': username,
        'supervisor': {
            'name': supervisor.full_name,
            'email': supervisor.email,
            'department': supervisor.department,
            'image': supervisor.image.url if supervisor.image else None,
        },
        'projects': projects,
        'total_projects': projects.count(),
        'approved_projects': projects.filter(approved='approved').count(),
        'pending_projects': projects.filter(approved='pending').count(),
        'supervised_students': Student.objects.filter(supervisor=supervisor).count(),
        'tech_stats': tech_stats,            
        'all_tech_stats': all_tech_stats,    
        'user_type': user_type,
        'exclude_style': True,
        'notifications': notifications,
    }

    return render(request, 'pages/myprojects.html', context)

def delete_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    
    if request.method == 'POST':
        project.delete()
        return redirect('my_project')  

    return redirect('my_project')


def logout_view(request):
    request.session.flush()  
    return redirect('landing')

def add(request):
    username = request.session.get('username')
    if not username:
        messages.error(request, "You must be logged in.")
        return redirect('login')
    notifications = []
    user_type = None
    if username:
        if Student.objects.filter(username=username).exists():
            user_type = 'student'
            user = Student.objects.get(username=username)
        elif Supervisor.objects.filter(username=username).exists():
            user = Supervisor.objects.get(username=username)
            user_type = 'supervisor'
            notifications = user.notifications.filter(is_read=False).order_by('-created_at')
        elif AdminUser.objects.filter(username=username).exists():
            user = AdminUser.objects.get(username=username)
            user_type = 'admin'

    supervisor = get_object_or_404(Supervisor, username=username)

    if request.method == 'POST':
        title = request.POST.get('projectTitle')
        genre = request.POST.get('techUsed')
        semester_id = request.POST.get('semester_id')
        grade = request.POST.get('grade')
        notes = request.POST.get('abstract')
        student_ids = request.POST.getlist('studentIDs[]')
        files = request.FILES.getlist('projectFiles[]')

        semester = get_object_or_404(Semester, id=semester_id)

        project = Project.objects.create(
            project_title=title,
            tech_used_type=genre,
            semester=semester,
            grade=grade,
            supervisor=supervisor,
            department=supervisor.department,
            abstract=notes
        )

        for sid in student_ids:
            try:
                student = Student.objects.get(user_id=sid)
                student.project = project
                student.save()
            except Student.DoesNotExist:
                continue

        for uploaded_file in files:
            File.objects.create(project=project, file=uploaded_file)

    students = Student.objects.filter(supervisor=supervisor, project__isnull=True)
    semesters = Semester.objects.all()

    return render(request, 'pages/Addproject.html', {
        'students': students,
        'semesters': semesters,
        'supervisor': supervisor,
        'user_type': user_type,
        #'exclude_style': True,   
        'notifications' : notifications
    })


def account_settings(request):
    if 'username' not in request.session:
        return redirect('login')

    username = request.session.get('username')
    user = None  
    user_type = None
    notifications = []

    if Student.objects.filter(username=username).exists():
        user = get_object_or_404(Student, username=username)
        user_type = 'student'
    elif Supervisor.objects.filter(username=username).exists():
        user = get_object_or_404(Supervisor, username=username)
        user_type = 'supervisor'
        notifications = user.notifications.filter(is_read=False).order_by('-created_at')

    elif AdminUser.objects.filter(username=username).exists():
        user = get_object_or_404(AdminUser, username=username)
        user_type = 'admin'
    else:
        return redirect('login')

    if request.method == 'POST':
        old_pw = request.POST.get('old_password')
        new_pw = request.POST.get('new_password')
        confirm_pw = request.POST.get('confirm_password')

        if not check_password(old_pw, user.password):
            messages.error(request, 'Old password is incorrect.')
        elif new_pw != confirm_pw:
            messages.error(request, 'New passwords do not match.')
        elif len(new_pw) < 8:
            messages.error(request, 'Password must be at least 8 characters.')
        else:
            user.password = make_password(new_pw)
            user.save()

            request.session['username'] = user.username
            request.session.modified = True

            messages.success(request, 'Password changed successfully.')
            return redirect('account_settings')

    return render(request, 'pages/settings.html', {
        'user_type': user_type,
        'exclude_style': True,
        'notifications' : notifications   
    })



def ProjectInfo(request, project_id):
    if 'username' not in request.session:
        return redirect('login')

    username = request.session.get('username')
    user_type = None

  
    if Student.objects.filter(username=username).exists():
        user_type = 'student'
    elif Supervisor.objects.filter(username=username).exists():
        user_type = 'supervisor'
    elif AdminUser.objects.filter(username=username).exists():
        user_type = 'admin'
    else:
        return redirect('login')

   
    project = get_object_or_404(Project, pk=project_id)

    
    students = Student.objects.filter(project_id=project_id)

    context = {
        'project': project,
        'students': students,
        'user_type': user_type,
    }
    return render(request, 'pages/projectinfo.html', context)

def view(request):
    if 'username' not in request.session:
        return redirect('login')

    username = request.session.get('username')
    user_type = None
    notifications = []

    
    if Student.objects.filter(username=username).exists():
        user = Student.objects.get(username=username)
        user_type = 'student'
    elif Supervisor.objects.filter(username=username).exists():
        user = Supervisor.objects.get(username=username)
        user_type = 'supervisor'
        notifications = user.notifications.filter(is_read=False).order_by('-created_at')

    elif AdminUser.objects.filter(username=username).exists():
        user = AdminUser.objects.get(username=username)
        user_type = 'admin'
    else:
        return redirect('login')

    
    projects_list = Project.objects.filter(approved='approved')
    paginator = Paginator(projects_list, 10)
    page_number = request.GET.get('page')
    projects = paginator.get_page(page_number)

    context = {
        'projects': projects,
        'user_type': user_type,
        'exclude_style': True,  
        'notifications' : notifications

    }
    return render(request, 'pages/view_project.html', context)





def search(request):
    if 'username' not in request.session:
        return redirect('login')

    username = request.session.get('username')
    user_type = None
    notifications = []

    
    if Student.objects.filter(username=username).exists():
        user = Student.objects.get(username=username)
        user_type = 'student'
    elif Supervisor.objects.filter(username=username).exists():
        user = Supervisor.objects.get(username=username)
        user_type = 'supervisor'
        notifications = user.notifications.filter(is_read=False).order_by('-created_at')
    elif AdminUser.objects.filter(username=username).exists():
        user = AdminUser.objects.get(username=username)
        user_type = 'admin'
    else:
        return redirect('login')
    query = request.GET.get('q')
    projects = []

    if query:
        service = SearchService()
        hybrid_results = service.search(query,top_k=100)

        for r in hybrid_results:
            meta = r.metadata
            projects.append({
                "project_id": meta.get("project_id", ""),
                "title": meta.get("project_title", ""),
                "abstract": meta.get("abstract", ""),
                "tech_used_type": meta.get("tech_used_type", ""),
                "supervisor": meta.get("supervisor_full_name", ""),
                "department": meta.get("department_name", ""),
                "grade": meta.get("grade", ""),
                "students": meta.get("students_full_names", []),
                "score": meta.get("score", 0),
            })

       
        projects.sort(key=lambda x: x['score'], reverse=True)

    return render(request, 'pages/search_results.html', {
        'results': projects,
        'query': query,
        'exclude_style' :True,
        'user_type': user_type,
        'notifications' : notifications


    })





def landing(request):
    count = Project.objects.count()
    count1 = Student.objects.count()+Supervisor.objects.count()
    count3 = Project.objects.filter(grade='A').count()
    msg = f"{count-1}+ senior projects already archived and accessible for all IT students"
    number_of_projects = f"{count-1}+"
    number_of_users= f"{count1} Users"
    number_of_top_graded_projects= f"{count3} projects graded A- or above  "
    return render(request, 'pages/landing.html',
    {'archived_message': msg,
    'number_of_projects': number_of_projects,
    'number_of_users': number_of_users,
    'number_of_top_graded_projects': number_of_top_graded_projects,
    })


def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = None
        user_type = None
        full_name = ""

       
        for model in [Student, Supervisor, AdminUser]:
            try:
                candidate = model.objects.get(username=username)
                if check_password(password, candidate.password):
                    user = candidate
                    user_type = candidate.user_type.capitalize()
                    full_name = candidate.full_name or candidate.username
                    break
            except model.DoesNotExist:
                continue

        if user:
            
            request.session['username'] = user.username
            request.session['user_type'] = user_type
            request.session['full_name'] = full_name

            
            if user_type == 'Student':
                return redirect('student_dashboard')
            elif user_type == 'Supervisor':
                return redirect('my_project')
            elif user_type == 'Admin':
                return redirect('admin_dashboard')
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('login')

    return render(request, 'pages/index.html')



def student_dashboard(request):
    if 'username' not in request.session:
        return redirect('login')

    username = request.session.get('username')
    student = get_object_or_404(Student, username=username)
    project = student.project

    all_projects = Project.objects.all()
    tech_counts = (
        all_projects
        .values('tech_used_type')
        .annotate(count=Count('tech_used_type'))
    )
    total = sum(item['count'] for item in tech_counts) or 1

    COLOR_MAP = {
        'web': '#007bff',
        'mobile': '#ffc107',
        'ai': '#dc3545',
        'cybersecurity': '#17a2b8',
        'datascience': '#28a745',
        'game': '#6f42c1',
        'other': '#343a40',
    }

    TECH_LABELS = dict(Project.TECH_CHOICES)

    def build_tech_stats(tech_counts, total):
        return [
            {
                'label': TECH_LABELS.get(item['tech_used_type'], item['tech_used_type']),
                'count': item['count'],
                'percentage': round((item['count'] / total) * 100),
                'color': COLOR_MAP.get(item['tech_used_type'], '#007bff'),
            }
            for item in tech_counts
        ]

    all_tech_stats = build_tech_stats(tech_counts, total)

    total_projects = Project.objects.count()
    department_projects = Project.objects.filter(department=student.department).count()
    supervisor_projects = Project.objects.filter(supervisor=student.supervisor).count()

    context = {
        'student': student,
        'project': project,
        'all_tech_stats': all_tech_stats,
        'exclude_style': True,
        'user_type': 'student',
        'total_projects': total_projects,
        'department_projects': department_projects,
        'supervisor_projects': supervisor_projects,
    }
    return render(request, 'pages/student_dashboard.html', context)


def supervisor_dashboard(request):
    if 'username' not in request.session:
        return redirect('login')

    username = request.session.get('username')
    supervisor = get_object_or_404(Supervisor, username=username)

    students = Student.objects.filter(supervisor=supervisor)
    projects = Project.objects.filter(supervisor=supervisor)
    files = File.objects.filter(project__in=projects)

    tech_counts = (
        projects
        .values('tech_used_type')
        .annotate(count=Count('tech_used_type'))
    )
    total = sum(item['count'] for item in tech_counts) or 1

    COLOR_MAP = {
        'web': '#007bff',
        'mobile': '#ffc107',
        'ai': '#dc3545',
        'cybersecurity': '#17a2b8',
        'datascience': '#28a745',
        'game': '#6f42c1',
        'other': '#343a40',
    }

    TECH_LABELS = dict(Project.TECH_CHOICES)

    def build_tech_stats(tech_counts, total):
        return [
            {
                'label': TECH_LABELS.get(item['tech_used_type'], item['tech_used_type']),
                'count': item['count'],
                'percentage': round((item['count'] / total) * 100),
                'color': COLOR_MAP.get(item['tech_used_type'], '#007bff'),
            }
            for item in tech_counts
        ]

    tech_stats = build_tech_stats(tech_counts, total)

    all_projects = Project.objects.all()
    all_tech_counts = (
        all_projects
        .values('tech_used_type')
        .annotate(count=Count('tech_used_type'))
    )
    all_total = sum(item['count'] for item in all_tech_counts) or 1
    all_tech_stats = build_tech_stats(all_tech_counts, all_total)
    notifications = supervisor.notifications.filter(is_read=False).order_by('-created_at')[:5]

    context = {
        'supervisor': supervisor,
        'students': students,
        'projects': projects,
        'files': files,
        'tech_stats': tech_stats,
        'all_tech_stats': all_tech_stats,
        'notifications': notifications,
    }
    return render(request, 'pages/supervisor_dashboard.html', context)


def admin_dashboard(request):
    if 'username' not in request.session:
        return redirect('login')

    username = request.session.get('username')
    admin = get_object_or_404(AdminUser, username=username)

    supervisors = Supervisor.objects.all()
    sup_stats = [
        {'supervisor': sup, 'student_count': Student.objects.filter(supervisor=sup).count()}
        for sup in supervisors
    ]

    context = {
        'admin': admin,
        'sup_stats': sup_stats,
    }
    return render(request, 'pages/admin_dashboard.html', context)