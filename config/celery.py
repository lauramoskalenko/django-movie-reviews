import os
from celery import Celery

# Устанавливаем модуль настроек Django по умолчанию для Celery
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Создаем экземпляр приложения
app = Celery('config')

# Загружаем настройки из settings.py (все настройки Celery должны начинаться с префикса CELERY_)
app.config_from_object('django.conf:settings', namespace='CELERY')

# Автоматически находим задачи в файлах tasks.py внутри каждого приложения
app.autodiscover_tasks()