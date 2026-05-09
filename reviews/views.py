from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Avg 
from .models import Movie, Review
from .forms import UserRegisterForm
from .tasks import analyze_review_task

def movie_list(request):
    query = request.GET.get('q')
    movies = Movie.objects.prefetch_related('genres')
    
    if query:
        movies = movies.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query) |
            Q(genres__name__icontains=query) 
        ).distinct()
    
    movies = movies.order_by('-release_date')
    return render(request, 'reviews/movie_list.html', {'movies': movies, 'query': query})

def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie.objects.prefetch_related('genres'), id=movie_id)
    
    # Обчислюємо рейтинг та схожі фільми (Етап №2)
    avg_rating = movie.review_set.filter(is_approved=True).aggregate(Avg('user_rating'))['user_rating__avg']
    similar_movies = Movie.objects.filter(
    genres__in=movie.genres.all()
).exclude(id=movie.id).distinct().order_by('?')[:8]
    
    reviews = movie.review_set.filter(is_approved=True).select_related('author').order_by('-created_at')
    
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        text = request.POST.get('text')
        user_rating = request.POST.get('user_rating')
        if text and user_rating:
            new_review = Review.objects.create(
                movie=movie, author=request.user, text=text, 
                user_rating=user_rating, is_approved=False 
            )
            analyze_review_task.delay(new_review.id)
            return redirect('movie_detail', movie_id=movie.id)

    return render(request, 'reviews/movie_detail.html', {
        'movie': movie, 
        'reviews': reviews, 
        'avg_rating': avg_rating, 
        'similar_movies': similar_movies
    })

@login_required
def toggle_watched(request, movie_id):
    if request.method == 'POST':
        movie = get_object_or_404(Movie, id=movie_id)
        profile = request.user.profile
        if movie in profile.watched_movies.all():
            profile.watched_movies.remove(movie)
        else:
            profile.watched_movies.add(movie)
    return redirect('movie_detail', movie_id=movie_id)

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('movie_list')
    else:
        form = UserRegisterForm()
    return render(request, 'reviews/register.html', {'form': form})

@login_required
def profile_view(request):
    profile = request.user.profile
    watched_movies = profile.watched_movies.all().prefetch_related('genres')
    return render(request, 'reviews/profile.html', {'watched_movies': watched_movies})
