from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """Create or edit a post. The author is set by the view, never by the form."""

    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        labels = {'title': 'Title', 'text': 'Text'}
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'input',
                'placeholder': 'Post title',
                'autocomplete': 'off',
            }),
            'text': forms.Textarea(attrs={
                'class': 'textarea',
                'rows': 10,
                'placeholder': 'Write your post...',
            }),
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('Title cannot be empty.')
        return title

    def clean_text(self):
        text = self.cleaned_data['text'].strip()
        if not text:
            raise forms.ValidationError('Post text cannot be empty.')
        return text
