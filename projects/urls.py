from django.urls import path
from django.views.generic import RedirectView
from . import views
app_name = 'projects'
urlpatterns = [
    path('', RedirectView.as_view(url='/projects/list/', permanent=False)),
    path('projects/list/', views.project_list, name='project_list'),
    path('projects/create-project/', views.project_create, name='create'),
    path('projects/<int:pk>/', views.project_detail, name='detail'),
    path('projects/<int:pk>/edit/', views.project_edit, name='edit'),
    path('projects/<int:pk>/toggle-participate/', views.toggle_participate, name='toggle_participate'),
    path('projects/<int:pk>/complete/', views.complete_project, name='complete'),
    path('projects/<int:pk>/toggle-favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('projects/favorites/', views.favorite_projects, name='favorites'),
    path('projects/<int:pk>/skills/add/', views.add_skill, name='add_skill'),
    path('projects/<int:pk>/skills/<int:skill_id>/remove/', views.remove_skill, name='remove_skill'),
    path('projects/skills/', views.skills_search, name='skills_search'),
]
