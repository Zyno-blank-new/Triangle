from django.contrib import admin
from django.urls import path 
from .views import add_nexuspost,update_user,account_data,get_mypost,user_details,get_nexusinfo,get_post, get_nexuspost,joined_nexus,join_nexus,post_upload,followers_list,following_list,csrf_l,delete_Nexus,add_nexus,user_list,add_user,following_post,add_like,add_comment,follow_user,unfollow_user,delete_comment,user_login,delete_user

urlpatterns = [
    path('add_nexuspost/',add_nexuspost),
    path('update_user/',update_user),
    path('account_data/',account_data),
    path('user_details/',user_details),
    path('csrf/',csrf_l),
    path('login/',user_login),
    path('signup/',add_user),
    path('userlist/', user_list),
    path('follow/',follow_user),
    path('unfollow/',unfollow_user),
    path('delete_user/',delete_user),
    path('add_comment/',add_comment),
    path('delete_comment/',delete_comment),
    path('add_like/',add_like),
    path('get_postlist/',following_post),
    path('add_nexus/',add_nexus),
    path('delete_nexus/',delete_Nexus),
    path('followinglist/',following_list),
    path('followerslist/',followers_list),
    path('add_post/',post_upload),
    path('join_nexus/',join_nexus),
    path('jnexus_list/',joined_nexus),
    path('get_nexuspost/',get_nexuspost),
    path('get_post/',get_post),
    path('get_mypost/',get_mypost),
    path('get_nexusinfo/',get_nexusinfo),
]
