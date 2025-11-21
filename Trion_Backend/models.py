from django.db import models

class User(models.Model):
    name = models.CharField(max_length=50)
    email = models.EmailField(max_length=254)
    password = models.CharField(max_length=50)
    
    class Meta:
        app_label = 'Trion_Backend'

class Post(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    user_id = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'Trion_Backend'