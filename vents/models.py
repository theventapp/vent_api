from django.db import models
from accounts.models import User

class Vent(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='vents')
    text = models.TextField()
    image = models.ImageField(upload_to='vents/', blank=True, null=True)
    video = models.FileField(upload_to='vents/videos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, related_name='liked_vents', blank=True)
    favorites = models.ManyToManyField(User, related_name='favorited_vents', blank=True)
    total_avocs = models.PositiveIntegerField(default=0) 

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Vent by {self.user.email} at {self.created_at}"

    @property
    def avoc(self):
        return self.likes.count() + self.comments.count() 

    def update_total_avocs(self):
        self.total_avocs = self.avoc  
        self.save(update_fields=['total_avocs'])
        if hasattr(self.user, 'update_verification_badge'):
            self.user.update_verification_badge()
        return self.total_avocs

    def add_like(self, user):
        if not self.likes.filter(id=user.id).exists():
            self.likes.add(user)
            self.update_total_avocs()
        return self.total_avocs

    def remove_like(self, user):
        if self.likes.filter(id=user.id).exists():
            self.likes.remove(user)
            self.update_total_avocs()
        return self.total_avocs

    def add_favorite(self, user):
        if not self.favorites.filter(id=user.id).exists():
            self.favorites.add(user)
            self.update_total_avocs() 
        return self.total_avocs

    def remove_favorite(self, user):
        if self.favorites.filter(id=user.id).exists():
            self.favorites.remove(user)
            self.update_total_avocs()  
        return self.total_avocs

class Comment(models.Model):
    vent = models.ForeignKey(Vent, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    parent_comment = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    likes = models.ManyToManyField(User, related_name='liked_comments', blank=True) 

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment on {self.vent} by {self.user.email}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.vent.update_total_avocs()

    def delete(self, *args, **kwargs):
        vent = self.vent
        super().delete(*args, **kwargs)
        vent.update_total_avocs()

    def add_like(self, user):
        if not self.likes.filter(id=user.id).exists():
            self.likes.add(user)
        return self.likes.count()

    def remove_like(self, user):
        if self.likes.filter(id=user.id).exists():
            self.likes.remove(user)
        return self.likes.count()