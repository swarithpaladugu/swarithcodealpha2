from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # ✅ Home Feed
    path('', views.home_feed, name='home_feed'),

    # ✅ Authentication
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    # ✅ Profile & Follow System
    path('profile/<str:username>/', views.profile_view, name='profile_view'),
    path('follow/<int:user_id>/', views.toggle_follow, name='toggle_follow'),

    # ✅ Likes & Comments
    path('like/<int:post_id>/', views.toggle_like, name='toggle_like'),
    path('comment/<int:post_id>/', views.add_comment, name='add_comment'),
]
