import json
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .models import Project, Skill
from .forms import ProjectForm


def project_list(request):
    qs = Project.objects.select_related('owner').prefetch_related('skills', 'participants').order_by('-created_at')
    active_skill = request.GET.get('skill', '').strip()
    if active_skill:
        qs = qs.filter(skills__name=active_skill)
    paginator = Paginator(qs.distinct(), 12)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'projects/project_list.html', {
        'projects': page_obj.object_list, 'page_obj': page_obj,
        'all_skills': Skill.objects.all().order_by('name'), 'active_skill': active_skill,
        'query_prefix': f'skill={active_skill}&' if active_skill else '',
    })


def project_detail(request, pk):
    project = get_object_or_404(Project.objects.select_related('owner').prefetch_related('skills', 'participants'), pk=pk)
    return render(request, 'projects/project-details.html', {'project': project})


def skills_search(request):
    q = request.GET.get('q', '').strip()
    skills = Skill.objects.filter(name__istartswith=q).order_by('name')[:10]
    return JsonResponse(list(skills.values('id', 'name')), safe=False)

@login_required
def project_create(request):
    form = ProjectForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect('projects:detail', pk=project.pk)
    return render(request, 'projects/create-project.html', {'form': form, 'is_edit': False})

@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.id:
        return HttpResponseForbidden('Недостаточно прав')
    form = ProjectForm(request.POST or None, instance=project)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('projects:detail', pk=project.pk)
    return render(request, 'projects/create-project.html', {'form': form, 'is_edit': True})

@login_required
@require_POST
def toggle_participate(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.status != 'open' or project.owner_id == request.user.id:
        return JsonResponse({'status': 'error', 'message': 'Участие недоступно'}, status=400)
    if project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user); participant = False
    else:
        project.participants.add(request.user); participant = True
    return JsonResponse({'status': 'ok', 'participant': participant})

@login_required
@require_POST
def complete_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.id:
        return JsonResponse({'status': 'error'}, status=403)
    project.status = 'closed'; project.save(update_fields=['status'])
    return JsonResponse({'status': 'ok'})

@login_required
@require_POST
def toggle_favorite(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.user.favorite_projects.filter(pk=pk).exists():
        request.user.favorite_projects.remove(project); favorite = False
    else:
        request.user.favorite_projects.add(project); favorite = True
    return JsonResponse({'status': 'ok', 'favorite': favorite})

@login_required
def favorite_projects(request):
    projects = request.user.favorite_projects.select_related('owner').prefetch_related('skills', 'participants').order_by('-created_at')
    return render(request, 'projects/favorite_projects.html', {'projects': projects})

@login_required
@require_POST
def add_skill(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.id:
        return JsonResponse({'error': 'forbidden'}, status=403)
    try:
        data = json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return JsonResponse({'error': 'invalid json'}, status=400)
    skill_id, name = data.get('skill_id'), (data.get('name') or '').strip()
    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id); created = False
    elif name:
        if len(name) > 124:
            return JsonResponse({'error': 'Название навыка не должно превышать 124 символа'}, status=400)
        skill, created = Skill.objects.get_or_create(name__iexact=name, defaults={'name': name})
    else:
        return JsonResponse({'error': 'skill_id or name required'}, status=400)
    added = not project.skills.filter(pk=skill.pk).exists()
    project.skills.add(skill)
    return JsonResponse({'id': skill.pk, 'skill_id': skill.pk, 'name': skill.name, 'created': created, 'added': added})

@login_required
@require_POST
def remove_skill(request, pk, skill_id):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.id:
        return JsonResponse({'error': 'forbidden'}, status=403)
    skill = get_object_or_404(Skill, pk=skill_id)
    if not project.skills.filter(pk=skill.pk).exists():
        return JsonResponse({'error': 'Связь не найдена'}, status=404)
    project.skills.remove(skill)
    return JsonResponse({'status': 'ok'})
