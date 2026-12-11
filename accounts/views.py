from django.shortcuts import render, redirect
from django.utils.datastructures import MultiValueDictKeyError
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from accounts.models import UserProfile
from movies.models import Comment, Movie
from django.contrib import messages
from accounts.models import UserProfile

# Create your views here.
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

 

def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "You have successfully logged in.")
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")
            return render(request, 'login.html')
    return render(request, 'login.html')



def logout_user(request):
    logout(request)
    messages.success(request,"Logged Out Successfully")
    return redirect('index')
    


def register_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        firstname = request.POST.get('firstname')
        lastname = request.POST.get('lastname')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        try:
            avatar = request.FILES['avatar']
        except MultiValueDictKeyError:
            avatar = None

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists. Please choose another username.')
            return render(request, 'login.html')
        messages.success(request,'Account Created Successfully')

        # Check if email already exists (optional)
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email is already registered. Please use a different email address.')
            return render(request, 'register.html')

        if password == password2:
            # Create the user
            user = User.objects.create_user(
                username=username,
                password=password
            )
            user.first_name = firstname
            user.last_name = lastname
            user.email = email
            user.save()

            # Create the user's profile
            profile = UserProfile(
                person=user,
                avatar=avatar
            )
            profile.save()

            # Log the user in
            login(request, user)
            messages.success(request, "Registration successful! Welcome, " + username + "!")
            return redirect('home')
        else:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'register.html')

    return render(request, 'register.html')



@login_required(login_url='login')
def user_profile(request):
    profile = UserProfile.objects.get(person=request.user)
    user_movies = Movie.objects.filter(owner=request.user)
    user_reviews = Comment.objects.filter(person=request.user)
    return render(request, 'profile.html',{
        'profile': profile,
        'user_movies': user_movies,
        'user_reviews': user_reviews,
    })

