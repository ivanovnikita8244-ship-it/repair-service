from django import forms
from django.forms import ModelForm
from .models import RepairRequest
from .models import RepairRequest, Comment
from .models import RepairRequest, Comment, Review, Profile

class RepairRequestForm(ModelForm):
    required_css_class = 'required'

    class Meta:
        model = RepairRequest
        fields = ['title', 'description', 'category', 'priority']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }
        labels = {
            'title': 'Краткое описание',
            'description': 'Подробности',
            'category': 'Категория',
            'priority': 'Приоритет',
        }

class CommentForm(ModelForm):
    
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'rows': 3, 
                'placeholder': 'Напишите ваш комментарий здесь...',
                'class': 'form-control' # Класс Bootstrap для красоты
            }),
        }
        labels = {
            'text': 'Ваш комментарий',
        }

from .models import Profile

class ProfileForm(ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'phone', 'address']
        widgets = {
            'phone': forms.TextInput(attrs={'placeholder': '+7 (999) 999-99-99'}),
        }

        from .models import Review

class ReviewForm(ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.Select(choices=[(i, f"{i} ⭐") for i in range(1, 6)]),
            'text': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Расскажите, как прошёл ремонт...'}),
        }
        labels = {
            'rating': 'Ваша оценка',
            'text': 'Текст отзыва',
        }