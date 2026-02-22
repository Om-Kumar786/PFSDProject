from django.urls import path
from . import views

urlpatterns = [
    path('add-marks/', views.add_marks, name='add_marks'),
    path('view-marks/', views.view_marks, name='view_marks'),
    path('add-attendance/', views.add_attendance, name='add_attendance'),
    path('view-attendance/', views.view_attendance, name='view_attendance'),
]
