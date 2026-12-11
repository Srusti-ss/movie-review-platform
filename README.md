# Movie Review Platform (M Review)

A full-stack, responsive Django movie review web application where users can browse movies, search and filter by genre, sort by latest releases, add and update movies, and post 1–10 ratings with reviews/comments.

## Features

- **User Authentication & Profiles**: Register with an optional profile avatar, log in, log out, and view a personal profile page showing uploaded movies and submitted reviews (`accounts` app).
- **Movie Catalog**: Browse movies with average star ratings, review counts, release years, and poster thumbnails (`movies` app).
- **Search, Filter & Sort**: Search movies by title, filter by genre (`Action`, `Comedy`, `Sci-Fi`, `Adventure`, `Drama`), and sort by latest additions.
- **Movie Management**: Authenticated users can add new movies (with duplicate title + producer validation) and edit existing movie details.
- **Ratings & Reviews**: Authenticated users can rate movies (1.00–10.00), write reviews/comments, edit comments, and delete comments along with their associated ratings.
- **Similar Movies**: Movie review pages display recommendations from the same genre.

## Tech Stack

- **Backend**: Python, Django
- **Database**: SQLite (`db.sqlite3` for local development)
- **Frontend**: Django Templates, Tailwind CSS (compiled to `static/style.css`), JavaScript (`static/script.js`)
- **Media Handling**: Pillow (`ImageField` for movie posters and user avatars)

## Project Structure

```text
├── accounts/          # User authentication, registration, and profile views/models
├── movie_review/      # Django project settings, root URLs, ASGI/WSGI config
├── movies/            # Movie, Rating, and Comment models, forms, views, and templates
├── static/            # CSS, JS, and static image assets
├── templates/         # Shared base and navbar templates
├── manage.py
└── requirements.txt
```

## Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/Srusti-ss/movie-review-platform.git
   cd movie-review-platform
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**
   ```bash
   python manage.py migrate
   ```

5. **(Optional) Create an admin superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```
   Open http://127.0.0.1:8000/ in your browser.
