from django.db import models
import uuid

class users(models.Model):
    name = models.CharField(max_length=25)
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    profile_picture_url = models.TextField(blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    website = models.CharField(max_length=255, blank=True, null=True)
    last_login = models.DateTimeField(blank=True, null=True)
    account_type = models.CharField(max_length=10, null=False)
    followers = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='following')
    def __str__(self):
        return self.username

class Post(models.Model):
    post_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(users, on_delete=models.CASCADE)
    caption = models.TextField(blank=True, null=True)
    image_url = models.TextField(null=False)
    created_at = models.DateTimeField(auto_now_add=True)

class Comments(models.Model):
    user = models.ForeignKey(users, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE,related_name='comments')
    comment_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class Likes(models.Model):
    user = models.ForeignKey(users, on_delete=models.CASCADE,)
    post = models.ForeignKey(Post, on_delete=models.CASCADE,related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

class Nexus(models.Model):
    name= models.CharField(max_length=25,unique=True)
    Private_mode= models.BooleanField(null=False)
    owner=models.ForeignKey(users, on_delete=models.CASCADE)
    photo= models.CharField(max_length=1000)
    banner= models.CharField(max_length=1000)
    bio = models.CharField(blank=True, null=True,max_length=255)
    members = models.ManyToManyField(users, related_name='groups_joined')
    posts = models.ManyToManyField(Post, related_name='n_post')

    def __str__(self):
        return self.name



    
