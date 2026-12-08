from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q
from .models import User, Skill
from .forms import RegisterForm, LoginForm, EditProfileForm, CustomPasswordChangeForm
import json

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('users:login')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})

from django.contrib.auth import authenticate # добавь в импорты наверху, если нет

def user_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                return redirect('projects:project_list')
            else:
                form.add_error(None, "Неверный имейл или пароль")
    else:
        form = LoginForm()
    return render(request, 'users/login.html', {'form': form})

def user_logout(request):
    logout(request)
    return redirect('projects:project_list')

def users_list(request):
    participants = User.objects.all().order_by('id')
    all_skills = Skill.objects.all()
    
    active_skill = request.GET.get('skill')
    if active_skill:
        participants = participants.filter(skills__name=active_skill)

    # Добавляем пагинацию по 12 пользователей, как в ТЗ
    from django.core.paginator import Paginator
    paginator = Paginator(participants, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'participants': participants, # оставим на всякий случай
        'page_obj': page_obj,         # ВОТ ЭТОГО НЕ ХВАТАЛО
        'all_skills': all_skills,
        'active_skill': active_skill,
    }
    return render(request, 'users/participants.html', context)

def user_detail(request, pk):
    user = get_object_or_404(User, pk=pk)
    return render(request, 'users/user-details.html', {'user': user})

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = EditProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('users:user_detail', pk=request.user.pk)
    else:
        form = EditProfileForm(instance=request.user)
    return render(request, 'users/edit_profile.html', {'form': form})

@login_required
def change_password(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user) # Чтобы не разлогинило
            return redirect('users:user_detail', pk=request.user.pk)
    else:
        form = CustomPasswordChangeForm(request.user)
    return render(request, 'users/change_password.html', {'form': form})

# --- AJAX для навыков (Вариант 2) ---

def skills_search(request):
    q = request.GET.get('q', '')
    skills = Skill.objects.filter(name__istartswith=q).order_by('name')[:10]
    data = [{'id': skill.id, 'name': skill.name} for skill in skills]
    return JsonResponse(data, safe=False)

@login_required
@require_POST
def add_skill(request, pk):
    if request.user.pk != pk:
        return JsonResponse({'error': 'Forbidden'}, status=403)
        
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        data = request.POST

    skill_id = data.get('skill_id')
    name = data.get('name')
    
    created = False
    added = False
    
    if skill_id:
        try:
            skill = Skill.objects.get(pk=skill_id)
        except Skill.DoesNotExist:
            return JsonResponse({'error': 'Skill not found'}, status=404)
    elif name:
        skill, created = Skill.objects.get_or_create(name__iexact=name, defaults={'name': name})
    else:
        return JsonResponse({'error': 'No data'}, status=400)
        
    if not request.user.skills.filter(pk=skill.pk).exists():
        request.user.skills.add(skill)
        added = True
        
    return JsonResponse({
        'id': skill.id, 
        'name': skill.name,
        'skill_id': skill.id, 
        'created': created, 
        'added': added
    })

@login_required
@require_POST
def remove_skill(request, pk, skill_id):
    if request.user.pk != pk:
        return JsonResponse({'error': 'Forbidden'}, status=403)
        
    try:
        skill = Skill.objects.get(pk=skill_id)
        if request.user.skills.filter(pk=skill.pk).exists():
            request.user.skills.remove(skill)
            return JsonResponse({'status': 'ok'})
    except Skill.DoesNotExist:
        pass
        
    return JsonResponse({'error': 'Not found'}, status=404)