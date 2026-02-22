from django.shortcuts import render


def add_marks(request):
    return render(request, "academics/add_marks.html")


def view_marks(request):
    return render(request, "academics/view_marks.html")


def add_attendance(request):
    return render(request, "academics/add_attendance.html")


def view_attendance(request):
    return render(request, "academics/view_attendance.html")
