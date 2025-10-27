from django.urls import path
from . import views
from admin_notification.views import check_notification_view


urlpatterns = [
    path('login', views.index, name='index'),
    path('', views.landing, name='landing'),
    path('search', views.search, name='search'),
    path('login/', views.login, name='login'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('supervisor/dashboard/', views.supervisor_dashboard, name='supervisor_dashboard'),
    path('viewproject', views.view, name='view_project'),
    path('addproject', views.add, name='add_project'),
    path('ProjectInfo/<str:project_id>/', views.ProjectInfo, name='ProjectInfo'),
    path('adminn/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('check/notification', check_notification_view, name="check_notifications"),
    path('myprojects', views.my_projects, name='my_project'),
    path('delete_project/<str:project_id>/', views.delete_project, name='DeleteProject'),
    path('check_similarity/', views.check_similarity, name='check_similarity'),
    path('projects/edit/<str:project_id>/', views.edit_project, name='edit_project'),
    path('settings/', views.account_settings, name='account_settings'),

    

]