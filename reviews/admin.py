from django.contrib import admin
from .models import Genre, Profile, Movie, Review

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'release_date')
    filter_horizontal = ('genres',)  # удобный выбор ManyToMany

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'movie', 'author', 'user_rating', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('text', 'movie__title', 'author__username')
    list_editable = ('is_approved',) # Дозволить вам як адміну швидко змінювати статус прямо зі списку

admin.site.register(Genre)
admin.site.register(Profile)