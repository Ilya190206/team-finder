from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('list/', views.users_list, name='users_list'),
    path('<int:pk>/', views.user_detail, name='user_detail'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('change-password/', views.change_password, name='change_password'),
    
    # AJAX
    path('skills/', views.skills_search, name='skills_search'),
    path('<int:pk>/skills/add/', views.add_skill, name='add_skill'),
    path('<int:pk>/skills/<int:skill_id>/remove/', views.remove_skill, name='remove_skill'),
]