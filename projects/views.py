from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from .models import Project
from .forms import ProjectForm
from users.models import Skill
import json

def project_list(request):
    projects = Project.objects.all().order_by('-created_at')
    
    all_skills = Skill.objects.all() 
    active_skill = request.GET.get('skill')
    
    if active_skill:
        projects = projects.filter(skills__name=active_skill)

    paginator = Paginator(projects, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'projects': page_obj,
        'page_obj': page_obj, 
        'all_skills': all_skills,
        'active_skill': active_skill,
    }
    return render(request, 'projects/project_list.html', context)

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    
  
    if request.method == 'POST' and 'add_skill' in request.POST:
        if project.owner == request.user:
            skill_name = request.POST.get('skill_name', '').strip()
            if skill_name:
                skill, created = Skill.objects.get_or_create(name__iexact=skill_name, defaults={'name': skill_name})
                project.skills.add(skill)
            return redirect('projects:project_detail', pk=project.pk)

    context = {
        'project': project,
    }
    return render(request, 'projects/project-details.html', context)

@login_required
def create_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            project.participants.add(request.user)
            return redirect('projects:project_detail', pk=project.pk)
    else:
        form = ProjectForm()
    
    context = {
        'form': form,
        'is_edit': False,
    }
    return render(request, 'projects/create-project.html', context)

@login_required
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner != request.user:
        return redirect('projects:project_detail', pk=project.pk)
        
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            return redirect('projects:project_detail', pk=project.pk)
    else:
        form = ProjectForm(instance=project)
    
    context = {
        'form': form,
        'is_edit': True,
    }
    return render(request, 'projects/create-project.html', context)

@login_required
def complete_project(request, pk):
    if request.method == 'POST':
        project = get_object_or_404(Project, pk=pk)
        if project.owner == request.user and project.status == 'open':
            project.status = 'closed'
            project.save()
            return JsonResponse({'status': 'ok', 'project_status': 'closed'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
@login_required
def toggle_participate(request, pk):
    if request.method == 'POST':
        project = get_object_or_404(Project, pk=pk)
        
  
        is_participant = request.user in project.participants.all()
        
        if is_participant:
            project.participants.remove(request.user)
            participant_status = False
        else:
            project.participants.add(request.user)
            participant_status = True
            
       
        return JsonResponse({
            'status': 'ok', 
            'participant': participant_status
        })
    return JsonResponse({'status': 'error'}, status=400)

import json
from users.models import Skill
from django.views.decorators.http import require_POST

def project_skills_search(request):
    q = request.GET.get('q', '')
    skills = Skill.objects.filter(name__istartswith=q).order_by('name')[:10]
    data = [{'id': skill.id, 'name': skill.name} for skill in skills]
    return JsonResponse(data, safe=False)

@login_required
@require_POST
def add_project_skill(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner != request.user:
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
        
    if not project.skills.filter(pk=skill.pk).exists():
        project.skills.add(skill)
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
@login_required
@require_POST
def remove_project_skill(request, pk, skill_id):
    project = get_object_or_404(Project, pk=pk)
    if project.owner != request.user:
        return redirect('projects:project_detail', pk=project.pk)
        
    try:
        skill = Skill.objects.get(pk=skill_id)
        if project.skills.filter(pk=skill.pk).exists():
            project.skills.remove(skill)
    except Skill.DoesNotExist:
        pass
        
    
    return redirect('projects:project_detail', pk=project.pk)

@login_required
@require_POST
def toggle_favorite(request, pk):
    project = get_object_or_404(Project, pk=pk)
    
    
    if request.user.favorites.filter(pk=project.pk).exists():
        request.user.favorites.remove(project)
        favorited = False
    else:
        request.user.favorites.add(project)
        favorited = True
        
    return JsonResponse({
        'status': 'ok', 
        'favorited': favorited
    })

@login_required
def favorite_projects(request):
  
    projects = request.user.favorites.all().order_by('-created_at')
    context = {
        'projects': projects,
    }
    return render(request, 'projects/favorite_projects.html', context)