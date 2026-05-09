from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # Подключаем стандартные пути авторизации (login, logout и др.)
    path('accounts/', include('django.contrib.auth.urls')),
    path('', include('reviews.urls')), 
]