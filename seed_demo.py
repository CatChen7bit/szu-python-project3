"""Create demo users and sample posts for local inspection.

Demo credentials (development only):
    admin / admin12345   (superuser, Django admin)
    alice / alice12345   (normal user)
    bob   / bob12345     (normal user)
"""
import os
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Blog.settings')

import django
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone

from blogs.models import BlogPost

User = get_user_model()

users = {
    'admin': ('admin12345', True, True),
    'alice': ('alice12345', False, False),
    'bob': ('bob12345', False, False),
}
for username, (password, is_staff, is_superuser) in users.items():
    user, _ = User.objects.get_or_create(username=username)
    user.is_staff = is_staff
    user.is_superuser = is_superuser
    user.email = f'{username}@example.com'
    user.set_password(password)
    user.save()

alice = User.objects.get(username='alice')
bob = User.objects.get(username='bob')
admin = User.objects.get(username='admin')

posts = [
    ('Welcome to the Blog', 'This is a short demo post created for the Django project. '
     'The home page lists every post from newest to oldest.', admin, 3),
    ('A Short Walk in Shenzhen', 'I walked through a park after class and took a few notes. '
     'This post belongs to alice and only alice can edit it.', alice, 2),
    ('Learning Django Forms', 'A ModelForm can create and edit a BlogPost. '
     'The author is set by the view instead of being typed by the user.', bob, 1),
    ('Protected Editing', 'Posts are public, but only signed-in users can create them. '
     'The edit view checks the author before processing the form.', alice, 0),
]
now = timezone.now()
for title, text, author, days_ago in posts:
    post, created = BlogPost.objects.get_or_create(
        title=title, defaults={'text': text, 'author': author})
    if created:
        BlogPost.objects.filter(pk=post.pk).update(
            date_added=now - timedelta(days=days_ago))

print('users:', User.objects.count(), 'posts:', BlogPost.objects.count())
