from django.test import TestCase
from django.contrib.auth.models import User
from .models import Movie, Review

class ReviewModelTest(TestCase):
    def setUp(self):
        """
        Підготовка даних: для створення рецензії нам потрібні користувач та фільм.
        """
        # Створюємо тестового користувача
        self.user = User.objects.create_user(username='testuser', password='password123')
        
        # Створюємо тестовий фільм (всі обов'язкові поля згідно з вашою моделлю)
        self.movie = Movie.objects.create(
            title="Тестовий фільм",
            description="Опис тестового фільму для юніт-тесту."
        )

        # Створюємо саму рецензію
        self.review = Review.objects.create(
            movie=self.movie,
            author=self.user,
            text="Цей текст має бути схвалений або відхилений ШІ.",
            user_rating=8  # Обов'язкове поле IntegerField у вашій моделі
        )

    def test_review_default_status(self):
        """
        КРИТИЧНИЙ ТЕСТ: Перевірка, що нова рецензія завжди створюється зі статусом False.
        Це підтверджує безпеку вашої системи модерації.
        """
        review = Review.objects.get(id=self.review.id)
        self.assertFalse(
            review.is_approved, 
            "Помилка: Нова рецензія не повинна бути схваленою автоматично!"
        )

    def test_review_str_method(self):
        """
        Тест на правильність відображення об'єкта (метод __str__)
        """
        expected_str = f"Review by {self.user.username} on {self.movie.title}"
        self.assertEqual(str(self.review), expected_str)

    def test_profile_signal_working(self):
        """
        Тест на сигнал: чи створюється автоматично Profile при створенні User?
        (Пункт вашої моделі про post_save сигнал)
        """
        self.assertTrue(hasattr(self.user, 'profile'), "Сигнал post_save не створив профіль для користувача!")