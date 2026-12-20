import json
from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from common.constants import SKILL_NAME_MAX_LENGTH, SKILL_SEARCH_LIMIT
from common.pagination import get_page

from .forms import ProjectForm
from .models import Project, Skill


def project_list(request):
    queryset = Project.objects.select_related("owner").prefetch_related(
        "skills", "participants"
    )
    active_skill = request.GET.get("skill", "").strip()
    if active_skill:
        queryset = queryset.filter(skills__name=active_skill)

    page_obj = get_page(queryset.distinct(), request)
    return render(
        request,
        "projects/project_list.html",
        {
            "projects": page_obj.object_list,
            "page_obj": page_obj,
            "all_skills": Skill.objects.all(),
            "active_skill": active_skill,
            "query_prefix": f"skill={active_skill}&" if active_skill else "",
        },
    )


def project_detail(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related(
            "skills", "participants"
        ),
        pk=project_id,
    )
    return render(
        request,
        "projects/project-details.html",
        {"project": project},
    )


def skills_search(request):
    query = request.GET.get("q", "").strip()
    skills = Skill.objects.filter(name__istartswith=query)[:SKILL_SEARCH_LIMIT]
    return JsonResponse(list(skills.values("id", "name")), safe=False)


@login_required
def project_create(request):
    form = ProjectForm(request.POST or None)
    if not form.is_valid():
        return render(
            request,
            "projects/create-project.html",
            {"form": form, "is_edit": False},
        )

    project = form.save(commit=False)
    project.owner = request.user
    project.save()
    project.participants.add(request.user)
    return redirect("projects:detail", project_id=project.pk)


@login_required
def project_edit(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return HttpResponseForbidden(
            "Редактировать проект может только его владелец."
        )

    form = ProjectForm(request.POST or None, instance=project)
    if not form.is_valid():
        return render(
            request,
            "projects/create-project.html",
            {"form": form, "is_edit": True},
        )

    form.save()
    return redirect("projects:detail", project_id=project.pk)


@login_required
@require_POST
def toggle_participate(request, project_id):
    project = get_object_or_404(Project, pk=project_id)

    if (
        project.status != Project.STATUS_OPEN
        or project.owner == request.user
    ):
        return JsonResponse(
            {"status": "error", "message": "Участие недоступно"},
            status=HTTPStatus.BAD_REQUEST,
        )

    is_participant = project.participants.filter(
        pk=request.user.pk
    ).exists()

    if is_participant:
        project.participants.remove(request.user)
    else:
        project.participants.add(request.user)

    return JsonResponse({
        "status": "ok",
        "participant": not is_participant,
    })


@login_required
@require_POST
def complete_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return JsonResponse(
            {"status": "error"},
            status=HTTPStatus.FORBIDDEN,
        )

    project.status = Project.STATUS_CLOSED
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok"})


@login_required
@require_POST
def toggle_favorite(request, project_id):
    project = get_object_or_404(Project, pk=project_id)

    is_favorite = request.user.favorite_projects.filter(
        pk=project.pk
    ).exists()

    if is_favorite:
        request.user.favorite_projects.remove(project)
    else:
        request.user.favorite_projects.add(project)

    return JsonResponse({
        "status": "ok",
        "favorite": not is_favorite,
    })


@login_required
def favorite_projects(request):
    projects = request.user.favorite_projects.select_related(
        "owner"
    ).prefetch_related("skills", "participants")
    return render(
        request,
        "projects/favorite_projects.html",
        {"projects": projects},
    )


@login_required
@require_POST
def add_skill(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return JsonResponse(
            {"error": "forbidden"},
            status=HTTPStatus.FORBIDDEN,
        )

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "invalid json"},
            status=HTTPStatus.BAD_REQUEST,
        )

    skill_id = data.get("skill_id")
    name = (data.get("name", "")).strip()
    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
        created = False
    elif name:
        if len(name) > SKILL_NAME_MAX_LENGTH:
            return JsonResponse(
                {
                    "error": (
                        "Название навыка не должно превышать "
                        f"{SKILL_NAME_MAX_LENGTH} символа"
                    )
                },
                status=HTTPStatus.BAD_REQUEST,
            )
        skill, created = Skill.objects.get_or_create(
            name__iexact=name,
            defaults={"name": name},
        )
    else:
        return JsonResponse(
            {"error": "skill_id or name required"},
            status=HTTPStatus.BAD_REQUEST,
        )

    added = not project.skills.filter(pk=skill.pk).exists()
    project.skills.add(skill)
    return JsonResponse(
        {
            "id": skill.pk,
            "skill_id": skill.pk,
            "name": skill.name,
            "created": created,
            "added": added,
        }
    )


@login_required
@require_POST
def remove_skill(request, project_id, skill_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        return JsonResponse(
            {"error": "forbidden"},
            status=HTTPStatus.FORBIDDEN,
        )

    skill = get_object_or_404(Skill, pk=skill_id)
    if not project.skills.filter(pk=skill.pk).exists():
        return JsonResponse(
            {"error": "Связь не найдена"},
            status=HTTPStatus.NOT_FOUND,
        )

    project.skills.remove(skill)
    return JsonResponse({"status": "ok"})
