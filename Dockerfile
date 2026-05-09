# Використовуємо офіційний легкий образ Python
FROM python:3.12-slim

# Встановлюємо робочу директорію всередині контейнера
WORKDIR /app

# Забороняємо Python створювати кеш-файли і буферизувати вивід у логах
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Встановлюємо системні бібліотеки, необхідні для роботи з PostgreSQL та компіляції пакетів
RUN apt-get update && apt-get install -y gcc libpq-dev

# Копіюємо файл із залежностями та встановлюємо їх
COPY requirements.txt /app/
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Копіюємо весь код проєкту в контейнер
COPY . /app/