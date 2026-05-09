from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Genre(models.Model):
    name = models.CharField(max_length=100)
    tmdb_id = models.IntegerField(unique=True, null=True, blank=True)

    def __str__(self):
        return self.name
    

class Movie(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    release_date = models.DateField(null=True, blank=True)
    poster_url = models.URLField(blank=True)
    genres = models.ManyToManyField(Genre)

    def __str__(self):
        return self.title
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    is_moderator = models.BooleanField(default=False)
    # НОВОЕ ПОЛЕ: Списки пересмотренного
    watched_movies = models.ManyToManyField(Movie, blank=True, related_name='watched_by')

    def __str__(self):
        return self.user.username

class Review(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    user_rating = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Єдине джерело правди для статусу модерації
    is_approved = models.BooleanField(default=False, verbose_name="Схвалено модератором")

    def __str__(self):
        return f"Review by {self.author.username} on {self.movie.title}"

# --- Сигнали ---
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)