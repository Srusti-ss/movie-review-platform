from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from django.db.models import Avg
from django.db.models.functions import Coalesce
from accounts.models import UserProfile
from movies.forms import CommentForm, MovieForm
from movies.models import Comment, Movie, Rating
from django.core.exceptions import ValidationError
# Utility to fetch or create a user profile
def get_or_create_user_profile(user):
    profile, created = UserProfile.objects.get_or_create(person=user)
    return profile

# Home page - List of movies

def index(request):
    query = request.GET.get('q', '')
    sort = request.GET.get('sort', '')
    category = request.GET.get('category', '')

    movies = Movie.objects.filter(title__icontains=query)

    if category:
        movies = movies.filter(category__icontains=category)

    if sort == 'popular':
        # Use Coalesce to replace NULL avg_rating values with 0
        movies = movies.annotate(avg_rating=Coalesce(Avg('ratings__rating'), 0)).order_by('-avg_rating')
    elif sort == 'latest':
        movies = movies.order_by('-created_at')

    context = {'movies': movies}

    if request.user.is_authenticated:  # Add profile info for logged-in users
        profile = get_or_create_user_profile(request.user)
        context['profile'] = profile

    return render(request, 'index.html', context)


# Add a movie
@login_required(login_url='login')
def add_movie(request):
    profile = get_or_create_user_profile(request.user)
    
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)
        
        if form.is_valid():
            movie = form.save(commit=False)
            movie.owner = request.user
            movie.slug = slugify(movie.title)

            # Check if a movie with the same title already exists
            if Movie.objects.filter(title=movie.title, producer=movie.producer).exists():
                form.add_error('title', 'A movie with this title and producer already exists.')  # Attach error to form
                messages.error(request, "A movie with this title and producer already exists.")  # Flash message
            else:
                movie.save()
                messages.success(request, "Movie added successfully!")
                return redirect('home')
    
    else:
        form = MovieForm()

    return render(request, 'add-movie.html', {
        'form': form,
        'profile': profile
    })

# Movie review page
@login_required(login_url='login')
def movie_review_page(request, slug, _id):
    movie = get_object_or_404(Movie, slug=slug, id=_id)
    profile = get_or_create_user_profile(request.user)
    comments = Comment.objects.filter(movie=movie).order_by('-created')

    similar_movies = Movie.objects.filter(category=movie.category).exclude(id=movie.id)

    if request.method == 'POST':
        try:
            rating = float(request.POST.get('rating', 0))
            if not (1.00 <= rating <= 10.00):  # Validating rating range
                rating = None
        except ValueError:
            rating = None

        comment = request.POST.get('comment', '').strip()
        if comment and rating is not None:
            rate = Rating.objects.create(movie=movie, rating=rating)
            Comment.objects.create(
                person=request.user,
                movie=movie,
                profile=profile,
                comment=comment,
                rate=rate
            )
            return redirect('review', slug=movie.slug, _id=movie.id)

    return render(request, 'review.html', {
        "movie": movie,
        "comments": comments,
        "similar_movies": similar_movies,
        "profile": profile
    })

# Update movie
@login_required(login_url='login')
def update_movie(request, movie_slug, movie_id):
    movie = get_object_or_404(Movie, slug=movie_slug, id=movie_id)
    profile = get_or_create_user_profile(request.user)

    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            return redirect('review', slug=movie.slug, _id=movie.id)
    else:
        form = MovieForm(instance=movie)

        return render(request, 'update_movie.html', {
        'form': form,
        'movie': movie,
        'profile': profile
    })

# Update comment
@login_required(login_url='login')
def update_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    if request.method == "POST":
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('review', slug=comment.movie.slug, _id=comment.movie.id)
    else:
        form = CommentForm(instance=comment)

    return render(request, "update_comment.html", {'form': form})

# Delete comment and associated rating
@login_required(login_url='login')
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    if request.method == "POST":
        # Check if the comment is associated with a rating
        if comment.rate:
            comment.rate.delete()  # Delete the associated rating
        comment.delete()  # Delete the comment
        messages.error(request, "Comment and associated rating deleted successfully!")
        return redirect('review', slug=comment.movie.slug, _id=comment.movie.id)

    return render(request, "delete_comment.html", {'comment': comment})
