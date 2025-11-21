from django.shortcuts import render
from django.db.models import Exists,OuterRef,Q
from .models import users,Post,Likes,Comments,Nexus
from django.core import serializers
from django.http import JsonResponse
from django.contrib import auth
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.middleware.csrf import get_token
from azure.storage.blob import BlobServiceClient
from django.views.decorators.http import require_http_methods
from django.db.models.functions import Random
import json
import uuid
import os
from datetime import datetime
constr =os.environ.get('CON_STR')
cont =os.environ.get('CONT')

@require_http_methods(["POST"]) 
def add_nexuspost(request):
    try:
        nexus = request.POST.get('nexus')
        post = request.POST.get('post')
        nexus_instance = Nexus.objects.get(id=nexus)
        post_instance= Post.objects.get(post_id=post)
        nexus_instance.posts.add(post_instance)
        nexus_instance.save()
        return JsonResponse({"result":True})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

@require_http_methods(["POST"]) 
def update_user(request):
    try:
        name = request.POST.get('name')
        bio = request.POST.get('bio')
        username= request.POST.get('username')
        Account_type = request.POST.get('Account_type').lower()
        file = request.FILES['file']
        if name and Account_type and file:
            filename = str(uuid.uuid4()) + '_' + str(datetime.now().timestamp()) + '_' + file.name
            blob_service_client = BlobServiceClient.from_connection_string(constr)
            container_client = blob_service_client.get_container_client(cont)
            blob_client = container_client.upload_blob(filename, file.read())
            blob_url = blob_client.url
            obj=users.objects.get(username=username)
            obj.name=name
            obj.username=username
            obj.profile_picture_url=blob_url
            obj.bio=bio
            obj.account_type=Account_type
            obj.save()
            return JsonResponse({'username':username})
        else :
            return JsonResponse({"username":""})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

@require_http_methods(["POST"])
def account_data(request):
    try:
        username = request.POST.get('username')
        user_data = users.objects.filter(username=username).values('name','profile_picture_url','account_type','bio')
        return JsonResponse({"result":list(user_data)})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

@require_http_methods(["POST"])
def user_details(request):
    try:
        username = request.POST.get('username')
        current_user = request.POST.get('current_user')
        user_instance = users.objects.get(username=username)
        current_instance = users.objects.get(username=current_user)
        if username and current_user :
            following =  list(user_instance.following.filter(~Q(account_type='ghost')).values('username','profile_picture_url','name'))
            followers =  list(user_instance.followers.filter(~Q(account_type='ghost')).values('username','profile_picture_url','name'))
            Posts =  list(Post.objects.filter(user=user_instance.id).order_by('-created_at').values('post_id','image_url','created_at'))
            user_info={
                'name': user_instance.name,
                'bio': user_instance.bio,
                'photo': user_instance.profile_picture_url,
                'following':len(following),
                'followers':len(followers),
                'posts':Posts,   
            }
            if username == current_user:
                user_info['following_list'] = following
                user_info['followers_list'] = followers
            user_info['following_status'] = current_instance.following.filter(username=username).exists()
            return JsonResponse({"result":user_info})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
   
@require_http_methods(["POST"])
def add_nexus(request):
    try:
        N_name= request.POST.get('N_name')
        mode= request.POST.get('mode') == 'true'
        admin= request.POST.get('admin')
        N_bio= request.POST.get('N_bio')
        profile = request.FILES['profile']
        banner = request.FILES['banner']
        admin_instance = users.objects.get(username=admin)
        if N_name and admin and profile and banner :
            filename = str(uuid.uuid4()) + '_' + str(datetime.now().timestamp()) + '_' + profile.name
            filename1 = str(uuid.uuid4()) + '_' + str(datetime.now().timestamp()) + '_' + banner.name
            blob_service_client = BlobServiceClient.from_connection_string(constr)
            container_client = blob_service_client.get_container_client(cont)
            blob_client = container_client.upload_blob(filename, profile.read())
            profile_url = blob_client.url
            blob_client = container_client.upload_blob(filename1, banner.read())
            banner_url = blob_client.url
            nexuses=Nexus(name=N_name,Private_mode=mode,owner=admin_instance,photo=profile_url,banner=banner_url,bio=N_bio,)
            nexuses.save()
            nexuses.members.add(admin_instance)
            return JsonResponse({"result":True})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

@require_http_methods(["POST"])    
def delete_Nexus(request):
    try: 
        N_name= request.POST.get('nexus')
        if N_name:
            nexus_instance=Nexus.objects.get(name=N_name)
            nexus_instance.delete()
            return JsonResponse({"result":True})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

@require_http_methods(["POST"])    
def add_like(request):
    try:
        user = request.POST.get('user')
        post = request.POST.get('post')
        if user and post  :
            user_instance = users.objects.get(username=user)
            post_instance= Post.objects.get(post_id=post)
            if Likes.objects.filter(user=user_instance, post=post_instance).exists():
                obj = Likes.objects.get(user=user_instance, post=post_instance)
                obj.delete()
                return JsonResponse({"result":True}) 
            else:
                obj= Likes(user=user_instance, post=post_instance)
                obj.save()
                return JsonResponse({"result":True})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

@require_http_methods(["POST"]) 
def add_user(request):
    try:
        name = request.POST.get('name')
        username= str(uuid.uuid4()) + '_' +str(name)+'_'+ str(datetime.now().timestamp())
        email = request.POST.get('email').lower()
        password = request.POST.get('password')
        #profile_picture_url = json_data.get('profile_picture_url')
        bio = request.POST.get('bio')
        Account_type = request.POST.get('Account_type').lower()
        file = request.FILES['file']
        if  name and username and email and password and Account_type and file:
            filename = str(uuid.uuid4()) + '_' + str(datetime.now().timestamp()) + '_' + file.name
            blob_service_client = BlobServiceClient.from_connection_string(constr)
            container_client = blob_service_client.get_container_client(cont)
            blob_client = container_client.upload_blob(filename, file.read())
            blob_url = blob_client.url
            obj=users(name=name,username=username, email=email, password=password,profile_picture_url=blob_url,bio=bio,account_type=Account_type)
            obj.save()
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()
            return JsonResponse({'username':username})
        else :
            return JsonResponse({"username":""})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
    
@require_http_methods(["POST"])
def delete_user(request):
    try:
        username =request.POST.get('username')
        if username :
            obj = users.objects.get(username=username)
            obj.delete()
            user = User.objects.get(username=username)
            user.delete()
            return JsonResponse({"result":True})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

@require_http_methods(["POST"])
def user_login(request):
    try:
        email = request.POST.get('email')
        password =request.POST.get('password')
        user= users.objects.get(email=email)
        if email and password:
            userauth = authenticate(username=user.username,password=password)
            if userauth is not None:
                return JsonResponse({'username':user.username,'mode':user.account_type})
            else:
                return JsonResponse({'username':""})
        else :
            return JsonResponse({"username":""})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

@require_http_methods(["POST"])
def post_upload(request):
    try:
        user = request.POST.get('username')
        user_instance = users.objects.get(username=user)
        caption = request.POST.get('caption')
        file = request.FILES['file']
        if user_instance and caption and file :
            filename = str(uuid.uuid4()) + '_' + str(datetime.now().timestamp()) + '_' + file.name
            blob_service_client = BlobServiceClient.from_connection_string(constr)
            container_client = blob_service_client.get_container_client(cont)
            blob_client = container_client.upload_blob(filename, file.read())
            blob_url = blob_client.url
            obj=Post(user=user_instance,caption=caption,image_url=blob_url)
            obj.save()
            return JsonResponse({"result":True})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
 
@require_http_methods(["POST"])
def add_comment(request):
    try:
        user = request.POST.get('username')
        post = request.POST.get('post')
        comment = request.POST.get('comment')
        if  user and post and comment:
            user_instance = users.objects.get(username=user)
            post_instance= Post.objects.get(post_id=post)
            obj= Comments(user=user_instance, post=post_instance,comment_text=comment)
            obj.save()
            return JsonResponse({"result":True})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
 
@require_http_methods(["POST"])
def delete_comment(request):
    try:
        comment = request.POST.get('comment_id') 
        if comment :
            obj = Comments.objects.get(comment_id = comment)
            obj.delete()
            return JsonResponse({"result":True})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
    
@require_http_methods(["POST"])   
def following_post(request):
    try:
        user = request.POST.get('username')
        user_instance = users.objects.get(username = user)
        if user_instance.account_type.lower()!='ghost':
            post_list = Post.objects.filter(user__followers__username=user).order_by('-created_at').values('post_id','image_url',liked=Exists(Likes.objects.filter(user=user_instance.id, post=OuterRef('post_id'))))
            return JsonResponse({"result": list(post_list)})
        else :     
            post_list = Post.objects.filter(user__account_type ='public').order_by(Random()).values('post_id','image_url')
            return JsonResponse({"result": list(post_list)})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

    
@require_http_methods(["POST"])
def get_mypost(request):
    try:
        username = request.POST.get('username')
        post_id = request.POST.get('postId')
        post = Post.objects.get(post_id=post_id)
        comments = post.comments.filter(~Q(user__account_type='ghost')).order_by('-created_at').all()
        likes = post.likes.filter(~Q(user__account_type='ghost')).all()
        user = post.user
        user_instance = users.objects.get(username = username)
        post_details = {
            'liked' : Likes.objects.filter(user=user_instance.id, post=post_id).exists(),
            'post_id': str(post.post_id),
            'user': {
                'username': user.username,
                'name':user.name,
                'profile_picture_url': user.profile_picture_url,
            },
            'caption': post.caption,
            'image_url': post.image_url,
            'created_at': post.created_at,
            'likes': [like.user.name for like in likes],
            'comments': [
                {
                    'user': {
                        'name': comment.user.name,
                        'profile_picture_url': comment.user.profile_picture_url,
                    },
                    'comment_text': comment.comment_text,
                    'created_at': comment.created_at,
                }
                for comment in comments
            ],
        }
        return JsonResponse({"result": post_details}) 
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

   
@require_http_methods(["POST"])
def get_post(request):
    try:
        username = request.POST.get('username')
        post_id = request.POST.get('postId')
        post = Post.objects.get(post_id=post_id)
        comments = post.comments.filter(user__username=username).order_by('-created_at').all()
        likes = post.likes.all()
        user = post.user
        nexus_list = Nexus.objects.filter(members__username=username).values('name','photo','id')
        user_instance = users.objects.get(username = username)
        post_details = {
            'liked' : Likes.objects.filter(user=user_instance.id, post=post_id).exists(),
            'post_id': str(post.post_id),
            'nexus_list': list(nexus_list),
            'user': {
                'username': user.username,
                'name':user.name,
                'profile_picture_url': user.profile_picture_url,
            },
            'caption': post.caption,
            'image_url': post.image_url,
            'created_at': post.created_at,
            'comments': [
                {
                    'user': {
                        'name': comment.user.name,
                        'profile_picture_url': comment.user.profile_picture_url,
                    },
                    'comment_text': comment.comment_text,
                    'created_at': comment.created_at,
                }
                for comment in comments
            ],
        }
        return JsonResponse({"result": post_details}) 
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})

   
@require_http_methods(["POST"])
def follow_user(request):
    try:
        user_id = request.POST.get('user_name')
        current_userid =request.POST.get('current_user')
        user_to_follow = users.objects.get(username=user_id)
        current_user = users.objects.get(username=current_userid)
        if  user_to_follow and current_user:
            current_user.following.add(user_to_follow)
            current_user.save()
            return JsonResponse({"result":True})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
 
@require_http_methods(["POST"])
def unfollow_user(request):
    try:
        user_id = request.POST.get('user_name')
        current_userid =request.POST.get('current_user')
        user_to_unfollow = users.objects.get(username=user_id)
        current_user = users.objects.get(username=current_userid)
        if user_to_unfollow and current_user :
            current_user.following.remove(user_to_unfollow)
            current_user.save()   
            return JsonResponse({"result":True})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
 
@require_http_methods(["POST"])
def user_list(request):
    try:
        username = request.POST.get('username')
        current_user = request.POST.get('current_user')
        if current_user:
            user_list = users.objects.filter(Q(name__icontains=username) & ~Q(account_type='ghost') & ~Q(username=current_user)).values('name', 'profile_picture_url', 'id', 'username')
            following_list = [id['id'] for id in users.objects.get(username=current_user).following.all().values('id')]
            data = []
            for user in user_list:
                user_details = {
                    'name': user['name'],
                    'username' : user['username'],
                    'url': user['profile_picture_url'],
                    'follow': user['id'] in following_list
                }
                data.append(user_details)
            return JsonResponse({'result': data})

        else :
            return JsonResponse({"result":""})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
 
def csrf_l(request):
    csrf_TOK = get_token(request)
    return JsonResponse({"csrf_tok":csrf_TOK})
 
@require_http_methods(["POST"])
def following_list(request):
    try:
        username = request.POST.get('username')
        user_instance = users.objects.get(username=username)
        if user_instance :
            following = [id['id'] for id in user_instance.following.all().values('id')]
            return JsonResponse({'num':len(following),'following':following})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})   
 
@require_http_methods(["POST"])
def followers_list(request):
    try:
        username = request.POST.get('username')
        user_instance = users.objects.get(username=username)
        if user_instance :
            followers = [id['id'] for id in user_instance.followers.all().values('id')]
            return JsonResponse({'num':len(followers),'followers':followers})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
 
@require_http_methods(["POST"])
def joined_nexus(request):
    try:
        username = request.POST.get('username')
        user_instance = users.objects.get(username=username)
        if user_instance.account_type!='ghost':
            nexus_list = Nexus.objects.filter(members__username=username).values('name','photo','id')
            exclu =[id['id'] for id in nexus_list]
            other_nexus = Nexus.objects.filter(~Q(id__in=exclu)).filter(Private_mode=False).values('name', 'photo', 'id')
            return JsonResponse({'nexus_list': list(nexus_list),'other_nexus':list(other_nexus)},safe=False)
        else :
            nexus_list = []
            other_nexus = Nexus.objects.filter(Private_mode=False).values('name', 'photo', 'id')
            return JsonResponse({'nexus_list': list(nexus_list),'other_nexus':list(other_nexus)},safe=False)
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
 
@require_http_methods(["POST"])
def join_nexus(request): 
    try:
        username = request.POST.get('username')
        Nexusname = request.POST.get('nexus')
        user_instance = users.objects.get(username=username)
        nexus_instance = Nexus.objects.get(id=Nexusname)
        if user_instance and nexus_instance: 
            if(nexus_instance.members.filter(username=username).exists()):
                nexus_instance.members.remove(user_instance)
            else:
                nexus_instance.members.add(user_instance)
            return JsonResponse({'result':True})
        else :
            return JsonResponse({"result":False})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
 
@require_http_methods(["POST"])
def get_nexuspost(request):
    try:
        name =request.POST.get('nexus')
        nexus_instance = Nexus.objects.get(Nexus_name=name)
        postList = [post['image_url'] for post in nexus_instance.post_url.all().values('image_url')]
        return JsonResponse({"result":list(post_list)})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
    
@require_http_methods(["POST"])
def get_nexusinfo(request):
    try:
        username = request.POST.get('username')
        nexusid =request.POST.get('nexus')
        nexus_instance = Nexus.objects.get(id=nexusid)
        Nexus_post = nexus_instance.posts.all().values('post_id','image_url')
        nexusInfo = {
            'name':nexus_instance.name,
            'banner':nexus_instance.banner,
            'bio':nexus_instance.bio,
            'photo':nexus_instance.photo,
            'id':nexus_instance.id,
            'status': nexus_instance.members.filter(username=username).exists(),
            'owner':nexus_instance.owner.username,
            'posts':list(Nexus_post),
        }
        return JsonResponse({"result":nexusInfo})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
    
@require_http_methods(["POST"])
def nexus_search(request):
    try:
        nexusname = request.POST.get('nexusname')
        current_user = request.POST.get('current_user')
        if current_user:
            nexus_list = Nexus.objects.filter(name__icontains=nexusname).values('name','photo','id','Private_mode')
            joined_list = [id['id'] for id in users.objects.get(username=current_user).groups_joined.all().values('id')]
            data = []
            for nexus in nexus_list:
                nexus_details = {
                    'name': nexus['name'],
                    'id' : nexus['id'],
                    'photo': nexus['photo'],
                    'joined': nexus['id'] in joined_list,
                    'mode' : nexus['Private_mode'],
                }
                data.append(nexus_details)
            return JsonResponse({'result': data})

        else :
            return JsonResponse({"result":""})
    except Exception as e:
        return JsonResponse({"result":False, "error_message": str(e)})
    
    
