from django.conf import settings
from django.db import models

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField(max_length=20, blank=True)
    bio = models.TextField(blank=True)
    profile_img = models.ImageField(upload_to="profiles/", blank=True, null=True)  # ← ใช้ชื่อ profile_img
    display_name = models.CharField(max_length=150, blank=True)

    def __str__(self):
        return f"Profile({self.user.username})"
