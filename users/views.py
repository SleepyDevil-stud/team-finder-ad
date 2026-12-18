import json
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.db import transaction
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from .forms import RegisterForm, LoginForm, ProfileForm
from .models import User


def register(request):
    if request.user.is_authenticated:
        return redirect('projects:project_list')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        user = User.objects.create_user(email=data['email'], name=data['name'], surname=data['surname'], phone=data['phone'], password=data['password'])
        login(request, user)
        return redirect('projects:project_list')
    return render(request, 'users/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('projects:project_list')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request, email=form.cleaned_data['email'], password=form.cleaned_data['password'])
        if user is not None:
            login(request, user)
            return redirect('projects:project_list')
        form.add_error(None, 'Неверный имейл или пароль')
    return render(request, 'users/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('projects:project_list')


def user_detail(request, pk):
    profile_user = get_object_or_404(User, pk=pk)
    return render(request, 'users/user-details.html', {'user': profile_user})


def participants_list(request):
    paginator = Paginator(User.objects.all().order_by('id'), 12)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'users/participants.html', {'participants': page_obj.object_list, 'page_obj': page_obj})

@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('users:profile', pk=request.user.pk)
    return render(request, 'users/edit_profile.html', {'form': form})

@login_required
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect('users:profile', pk=user.pk)
    return render(request, 'users/change_password.html', {'form': form})
