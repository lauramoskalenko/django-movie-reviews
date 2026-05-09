import os
import requests
import time
from django.core.management.base import BaseCommand
from reviews.models import Movie, Genre
# Прибираємо load_dotenv, бо Docker і так прокидає змінні з .env автоматично

class Command(BaseCommand):
    help = 'Завантажує фільми та жанри з TMDB з підтримкою пагінації'

    def add_arguments(self, parser):
        # Додаємо аргумент --pages. За замовчуванням 2, як у тебе було.
        parser.add_argument(
            '--pages', 
            type=int, 
            default=2, 
            help='Кількість сторінок для завантаження (1 сторінка = 20 фільмів)'
        )

    def handle(self, *args, **options):
        api_key = os.getenv('TMDB_API_KEY')
        pages = options['pages']

        if not api_key:
            self.stderr.write(self.style.ERROR("Помилка: TMDB_API_KEY не знайдено!"))
            return

        base_url = "https://api.themoviedb.org/3"
        img_base_url = "https://image.tmdb.org/t/p/w500"

        # 1. Оновлення жанрів
        self.stdout.write("Оновлення довідника жанрів...")
        genre_url = f"{base_url}/genre/movie/list?api_key={api_key}&language=uk-UA"
        try:
            genres_res = requests.get(genre_url, timeout=10)
            genres_data = genres_res.json().get('genres', [])
            for g in genres_data:
                Genre.objects.get_or_create(tmdb_id=g['id'], defaults={'name': g['name']})
        except Exception as e:
            self.stderr.write(f"Не вдалося оновити жанри: {e}")

        # 2. Масове завантаження фільмів
        self.stdout.write(f"Починаємо завантаження {pages} сторінок фільмів...")
        
        total_created = 0
        for page in range(1, pages + 1):
            self.stdout.write(f"Обробка сторінки {page}...")
            movie_url = f"{base_url}/movie/popular?api_key={api_key}&language=uk-UA&page={page}"
            
            try:
                response = requests.get(movie_url, timeout=10)
                movies_data = response.json().get('results', [])

                for m in movies_data:
                    # update_or_create — це добре, він не створює дублів
                    movie, created = Movie.objects.update_or_create(
                        title=m['title'],
                        defaults={
                            'description': m.get('overview', ''),
                            'release_date': m.get('release_date') or None,
                            'poster_url': f"{img_base_url}{m['poster_path']}" if m.get('poster_path') else ""
                        }
                    )

                    genre_ids = m.get('genre_ids', [])
                    db_genres = Genre.objects.filter(tmdb_id__in=genre_ids)
                    movie.genres.set(db_genres)

                    if created:
                        total_created += 1
                
                # Невеликий "відпочинок" для API, щоб не отримати бан
                time.sleep(0.2)

            except Exception as e:
                self.stderr.write(f"Помилка на сторінці {page}: {e}")
                continue

        self.stdout.write(self.style.SUCCESS(f"Готово! Додано нових фільмів: {total_created}"))