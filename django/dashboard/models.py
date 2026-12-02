from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('pm', 'Project Manager'),
        ('apm', 'Assistant Project Manager'),
        ('me', 'M&E'),
        ('agribiz', 'Agri Business Coordinator'),
    )
    
    SECTOR_CHOICES = (
        ('Gitoki', 'Gitoki'),
        ('Kabarore', 'Kabarore'),
        ('', 'None'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='me')
    sector = models.CharField(max_length=50, choices=SECTOR_CHOICES, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

# Automatically create or update a profile when a user is saved
@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        # New user: create a fresh profile
        UserProfile.objects.create(user=instance)
    else:
        # Existing user: check if profile exists, if not, create it
        try:
            instance.profile.save()
        except UserProfile.DoesNotExist:
            UserProfile.objects.create(user=instance)