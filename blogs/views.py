from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def post_list(request):
    """Public home page: all posts, newest first."""
    posts = BlogPost.objects.select_related('author').all()
    return render(request, 'blogs/post_list.html', {'posts': posts})


def post_detail(request, pk):
    """Public detail page."""
    post = get_object_or_404(BlogPost.objects.select_related('author'), pk=pk)
    return render(request, 'blogs/post_detail.html', {'post': post})


@login_required
def post_new(request):
    """Only authenticated users may create a post."""
    if request.method == 'POST':
        form = BlogPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect(post.get_absolute_url())
    else:
        form = BlogPostForm()
    return render(request, 'blogs/post_form.html', {
        'form': form,
        'title': 'New post',
    })


@login_required
def post_edit(request, pk):
    """Only the post's author may edit it; check before processing the form."""
    post = get_object_or_404(BlogPost, pk=pk)
    if post.author != request.user:
        raise PermissionDenied('You can only edit your own posts.')

    if request.method == 'POST':
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect(post.get_absolute_url())
    else:
        form = BlogPostForm(instance=post)

    return render(request, 'blogs/post_form.html', {
        'form': form,
        'title': 'Edit post',
        'post': post,
    })
