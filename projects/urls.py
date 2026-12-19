from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("projects/list/", views.project_list, name="project_list"),
    path("projects/create-project/", views.project_create, name="create"),
    path(
        "projects/<int:project_id>/",
        views.project_detail,
        name="detail",
    ),
    path(
        "projects/<int:project_id>/edit/",
        views.project_edit,
        name="edit",
    ),
    path(
        "projects/<int:project_id>/toggle-participate/",
        views.toggle_participate,
        name="toggle_participate",
    ),
    path(
        "projects/<int:project_id>/complete/",
        views.complete_project,
        name="complete",
    ),
    path(
        "projects/<int:project_id>/toggle-favorite/",
        views.toggle_favorite,
        name="toggle_favorite",
    ),
    path("projects/favorites/", views.favorite_projects, name="favorites"),
    path(
        "projects/<int:project_id>/skills/add/",
        views.add_skill,
        name="add_skill",
    ),
    path(
        "projects/<int:project_id>/skills/<int:skill_id>/remove/",
        views.remove_skill,
        name="remove_skill",
    ),
    path("projects/skills/", views.skills_search, name="skills_search"),
]
