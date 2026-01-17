from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('download-zip/', views.download_zip, name='download_zip'),
    path('delete-all/', views.delete_all, name='delete_all'),  # <--- THIS WAS MISSING
    
]