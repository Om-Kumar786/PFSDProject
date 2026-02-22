from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import Group, User
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render


def ensure_initial_users():
    Group.objects.get_or_create(name="teacher")
    Group.objects.get_or_create(name="student")

    admin_user, _ = User.objects.get_or_create(username="admin")
    admin_user.set_password("admin123")
    admin_user.is_staff = True
    admin_user.is_superuser = True
    admin_user.save()

    teacher_user, _ = User.objects.get_or_create(username="teacher")
    teacher_user.set_password("teacher123")
    teacher_user.is_staff = False
    teacher_user.is_superuser = False
    teacher_user.save()
    teacher_user.groups.clear()
    teacher_user.groups.add(Group.objects.get(name="teacher"))

    student_user, _ = User.objects.get_or_create(username="student")
    student_user.set_password("student123")
    student_user.is_staff = False
    student_user.is_superuser = False
    student_user.save()
    student_user.groups.clear()
    student_user.groups.add(Group.objects.get(name="student"))


def login_view(request):
    ensure_initial_users()

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        role = request.POST.get("role", "student")
        user = authenticate(request, username=username, password=password)

        if user is None:
            messages.error(request, "Invalid username or password.")
            return render(request, "accounts/login.html")

        role_allowed = (
            (role == "admin" and user.is_superuser)
            or (role == "teacher" and user.groups.filter(name="teacher").exists())
            or (role == "student" and user.groups.filter(name="student").exists())
        )

        if not role_allowed:
            messages.error(request, "This account does not have access to the selected role.")
            return render(request, "accounts/login.html")

        login(request, user)
        role_redirects = {
            "student": "student_dashboard",
            "teacher": "teacher_dashboard",
            "admin": "admin_dashboard",
        }
        if role in role_redirects:
            return redirect(role_redirects[role])
        messages.error(request, "Please select a valid role.")
    return render(request, "accounts/login.html")


def _is_teacher(user):
    return user.groups.filter(name="teacher").exists()


def _is_student(user):
    return user.groups.filter(name="student").exists()


@login_required(login_url="login")
def student_dashboard(request):
    if not _is_student(request.user):
        messages.error(request, "You are not authorized for the student dashboard.")
        return redirect("login")
    return render(request, "accounts/student_dashboard.html")


@login_required(login_url="login")
def teacher_dashboard(request):
    if not _is_teacher(request.user):
        messages.error(request, "You are not authorized for the teacher dashboard.")
        return redirect("login")
    return render(request, "accounts/teacher_dashboard.html")


@login_required(login_url="login")
def admin_dashboard(request):
    if not request.user.is_superuser:
        messages.error(request, "You are not authorized for the admin dashboard.")
        return redirect("login")

    teachers = User.objects.filter(groups__name="teacher").order_by("username")
    students = User.objects.filter(groups__name="student").order_by("username")
    return render(
        request,
        "accounts/admin_dashboard.html",
        {"teachers": teachers, "students": students},
    )


def logout_view(request):
    logout(request)
    return redirect("login")
