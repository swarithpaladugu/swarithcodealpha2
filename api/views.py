from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Post, Comment, Like, Profile
from django import forms
from django.contrib.auth.forms import UserCreationForm

# --- Forms ---
class PostForm(forms.ModelForm):
    content = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'What is on your mind?'}),
        label=''
    )
    class Meta:
        model = Post
        fields = ['content']

class CommentForm(forms.ModelForm):
    text = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Write a comment...'}),
        label=''
    )
    class Meta:
        model = Comment
        fields = ['text']
# -----------------------

# --- Registration view ---
def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    # *** MODIFIED LINE: Changed 'api/register.html' to 'registration/register.html' ***
    return render(request, 'registration/register.html', {'form': form})

# --- Home feed ---
@login_required
def home_feed(request):
    user_profile = request.user.profile
    following_users_ids = user_profile.following.values_list('id', flat=True)
    
    posts = Post.objects.filter(
        Q(user=request.user) | Q(user_id__in=following_users_ids)
    ).distinct().select_related('user').prefetch_related('likes', 'comments')

    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            new_post = form.save(commit=False)
            new_post.user = request.user
            new_post.save()
            return redirect('home_feed')
    else:
        form = PostForm()

    context = {
        'posts': posts,
        'form': form,
        'comment_form': CommentForm(),
    }
    # *** MODIFIED LINE: Changed 'api/home.html' to 'registration/home.html' ***
    return render(request, 'registration/home.html', context)

# --- Profile view ---
@login_required
def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(user=user).select_related('user')
    is_following = False
    
    if request.user.is_authenticated and request.user != user:
        is_following = user.profile.followers.filter(pk=request.user.pk).exists()

    context = {
        'target_user': user,
        'posts': posts,
        'is_following': is_following,
        'comment_form': CommentForm(),
    }
    # *** MODIFIED LINE: Changed 'api/profile.html' to 'registration/profile.html' ***
    return render(request, 'registration/profile.html', context)

# --- Follow / Unfollow ---
@login_required
def toggle_follow(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)
    if request.user == target_user:
        return redirect('profile_view', username=target_user.username)

    current_user_profile = request.user.profile
    if current_user_profile.following.filter(pk=target_user.pk).exists():
        current_user_profile.following.remove(target_user)
    else:
        current_user_profile.following.add(target_user)

    return redirect('profile_view', username=target_user.username)

# --- Like / Unlike ---
@login_required
def toggle_like(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    like_qs = Like.objects.filter(user=request.user, post=post)

    if like_qs.exists():
        like_qs.delete()
    else:
        Like.objects.create(user=request.user, post=post)

    return redirect(request.META.get('HTTP_REFERER', 'home_feed'))

# --- Add Comment ---
@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.user = request.user
            comment.save()
            return redirect(request.META.get('HTTP_REFERER', 'home_feed'))
    
    return redirect('home_feed')