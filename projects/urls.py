from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    path('list/', views.project_list, name='project_list'),
    path('create-project/', views.create_project, name='create_project'),
    path('<int:pk>/toggle-favorite/', views.toggle_favorite, name='toggle_favorite'),
    
    path('skills/', views.project_skills_search, name='project_skills_search'),
    
    path('<int:pk>/', views.project_detail, name='project_detail'),
    path('<int:pk>/edit/', views.edit_project, name='edit_project'),
    path('<int:pk>/complete/', views.complete_project, name='complete_project'),
    path('<int:pk>/toggle-participate/', views.toggle_participate, name='toggle_participate'),
    path('favorites/', views.favorite_projects, name='favorite_projects'),
    
    path('<int:pk>/skills/add/', views.add_project_skill, name='add_project_skill'),
    path('<int:pk>/skills/<int:skill_id>/remove/', views.remove_project_skill, name='remove_project_skill'),
]