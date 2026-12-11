import uuid
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg
from decimal import Decimal, ROUND_HALF_UP

from accounts.models import UserProfile

# Movie model
class Movie(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=120)  # Removed unique=True since we're validating manually
    slug = models.SlugField(max_length=180, null=True, blank=True, unique_for_date='created_at')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='movies')
    image = models.ImageField(upload_to='movies', default='default_bg.jpg')
    producer = models.CharField(max_length=100)
    year = models.CharField(max_length=4)
    category = models.CharField(max_length=50)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.title} uploaded by {self.owner}"

    def save(self, *args, **kwargs):
        # Check if a movie with the same title exists (case-insensitive)
        if Movie.objects.filter(
        title__iexact=self.title,
        producer__iexact=self.producer
    ).exclude(id=self.id).exists():
            raise ValidationError(f"A movie with the title '{self.title}' and producer '{self.producer}' already exists.")
        super(Movie, self).save(*args, **kwargs)

    def average_rating(self):
        avg_rating = self.ratings.aggregate(avg=Avg('rating'))['avg']
        if avg_rating is None:
            return Decimal('0.00')
        return Decimal(avg_rating).quantize(Decimal('0.00'), rounding=ROUND_HALF_UP)


# Rating model
class Rating(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='ratings')
    rating = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0.0,
        validators=[MinValueValidator(1.00), MaxValueValidator(10.00)]
    )

    def __str__(self) -> str:
        return f"Rating {self.rating} for {self.movie}"


# Comment model
class Comment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    person = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='comment_profile')
    rate = models.ForeignKey(Rating, on_delete=models.CASCADE, related_name='rate', blank=True, null=True)
    comment = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Comment {self.comment} for {self.movie}"
