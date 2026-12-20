from django.contrib.auth import (
    authenticate,
    login,
    logout,
    update_session_auth_hash,
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import get_object_or_404, redirect, render

from common.pagination import get_page

from .forms import LoginForm, ProfileForm, RegisterForm
from .models import User


def register(request):
    if request.user.is_authenticated:
        return redirect("projects:project_list")

    form = RegisterForm(request.POST or None)
    if not form.is_valid():
        return render(request, "users/register.html", {"form": form})

    user = form.save()
    login(request, user)
    return redirect("projects:project_list")


def user_login(request):
    if request.user.is_authenticated:
        return redirect("projects:project_list")

    form = LoginForm(request.POST or None)
    if not form.is_valid():
        return render(request, "users/login.html", {"form": form})

    user = authenticate(
        request,
        email=form.cleaned_data["email"],
        password=form.cleaned_data["password"],
    )
    if user is None:
        form.add_error(None, "Неверный имейл или пароль")
        return render(request, "users/login.html", {"form": form})

    login(request, user)
    return redirect("projects:project_list")


def user_logout(request):
    logout(request)
    return redirect("projects:project_list")


def user_detail(request, user_id):
    profile_user = get_object_or_404(User, pk=user_id)
    return render(
        request,
        "users/user-details.html",
        {"user": profile_user},
    )


def participants_list(request):
    page_obj = get_page(User.objects.all(), request)
    return render(
        request,
        "users/participants.html",
        {"participants": page_obj.object_list, "page_obj": page_obj},
    )


@login_required
def edit_profile(request):
    form = ProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user,
    )
    if not form.is_valid():
        return render(request, "users/edit_profile.html", {"form": form})

    form.save()
    return redirect("users:profile", user_id=request.user.pk)


@login_required
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if not form.is_valid():
        return render(request, "users/change_password.html", {"form": form})

    user = form.save()
    update_session_auth_hash(request, user)
    return redirect("users:profile", user_id=user.pk)
