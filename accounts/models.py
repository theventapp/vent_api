from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid
from django.apps import apps
from django.db.models import Sum

class User(AbstractUser):
    email = None
    username = models.CharField(max_length=150, unique=True)
    is_verified = models.BooleanField(default=False)
    verification_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    is_vent_badge = models.BooleanField(default=False)
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.username

    def update_verification_badge(self):
        Vent = apps.get_model('vents', 'Vent')
        total = Vent.objects.filter(user=self).aggregate(total=Sum('total_avocs'))['total'] or 0
        if total >= 15000:
            self.is_vent_badge = True
            self.save(update_fields=['is_vent_badge'])
        return self.is_vent_badge

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    profile_pic = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def __str__(self):
        return f"Profile for {self.user.username}"
