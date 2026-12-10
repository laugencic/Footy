from django.db import models
from django.contrib.auth.models import User
# Create your models here.


class Profile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='profile',null=True,blank=True)
    
    profile_picture=models.FileField(blank=True,null=True,upload_to='profile_pictures')

    def __str__(self):
        return f"{self.user}'s profile"