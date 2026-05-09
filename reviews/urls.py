from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.movie_list, name='movie_list'),
    path('movie/<int:movie_id>/', views.movie_detail, name='movie_detail'),
    
    # НОВИЙ МАРШРУТ ДЛЯ КНОПКИ
    path('movie/<int:movie_id>/toggle-watched/', views.toggle_watched, name='toggle_watched'),
    
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='reviews/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='movie_list'), name='logout'),
    path('profile/', views.profile_view, name='profile'),
]
