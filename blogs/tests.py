from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost

User = get_user_model()


class BlogPostTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username='alice', password='alice12345')
        self.bob = User.objects.create_user(username='bob', password='bob12345')
        self.first = BlogPost.objects.create(
            title='First post', text='First body', author=self.alice)
        self.second = BlogPost.objects.create(
            title='Second post', text='Second body', author=self.bob)
        # Make the ordering deterministic instead of relying on creation timing.
        BlogPost.objects.filter(pk=self.first.pk).update(
            date_added=timezone.now() - timedelta(days=1))
        BlogPost.objects.filter(pk=self.second.pk).update(
            date_added=timezone.now())
        self.first.refresh_from_db()
        self.second.refresh_from_db()

    def test_post_list_is_public_and_newest_first(self):
        response = self.client.get(reverse('blogs:post_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'First post')
        self.assertContains(response, 'Second post')
        titles = [post.title for post in response.context['posts']]
        self.assertEqual(titles, ['Second post', 'First post'])

    def test_post_detail_is_public(self):
        response = self.client.get(
            reverse('blogs:post_detail', args=[self.first.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'First body')

    def test_missing_post_returns_404(self):
        response = self.client.get(
            reverse('blogs:post_detail', args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_new_post_requires_login(self):
        new_url = reverse('blogs:post_new')
        response = self.client.get(new_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)
        before = BlogPost.objects.count()
        response = self.client.post(new_url, {'title': 'Anon', 'text': 'Anon'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BlogPost.objects.count(), before)

    def test_logged_in_user_can_create_post_with_author(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse('blogs:post_new'),
            {'title': 'Alice new post', 'text': 'New body'},
        )
        post = BlogPost.objects.get(title='Alice new post')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, post.get_absolute_url())
        self.assertEqual(post.author, self.alice)

    def test_empty_form_is_rejected(self):
        self.client.force_login(self.alice)
        before = BlogPost.objects.count()
        response = self.client.post(
            reverse('blogs:post_new'), {'title': '   ', 'text': '   '})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(BlogPost.objects.count(), before)
        self.assertContains(response, 'This field is required.')

    def test_edit_requires_login(self):
        response = self.client.get(
            reverse('blogs:post_edit', args=[self.first.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    def test_owner_can_edit_post(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse('blogs:post_edit', args=[self.first.pk]),
            {'title': 'Updated title', 'text': 'Updated body'},
        )
        self.first.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.first.title, 'Updated title')
        self.assertEqual(self.first.text, 'Updated body')

    def test_other_user_cannot_edit_post(self):
        self.client.force_login(self.bob)
        url = reverse('blogs:post_edit', args=[self.first.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)
        response = self.client.post(url, {'title': 'Hijacked', 'text': 'Nope'})
        self.assertEqual(response.status_code, 403)
        self.first.refresh_from_db()
        self.assertEqual(self.first.title, 'First post')

    def test_login_page_is_available(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Log in')
