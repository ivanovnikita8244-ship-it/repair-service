from django.shortcuts import render, get_object_or_404
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView
from .forms import RepairRequestForm, CommentForm
from .models import RepairRequest, Category, Client, Comment

from .models import RepairRequest, Category, Client
from .forms import RepairRequestForm
from django.views.generic.edit import CreateView
from django.contrib.auth.forms import UserCreationForm

from django.db.models import Avg
from django.contrib.auth.models import User
from .models import RepairRequest, Review
from django.db import models
from .models import Price

class Register(CreateView):
    template_name = 'registration/register.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('login')


@login_required(login_url=reverse_lazy('login'))
def request_create(request):
    submitted = False
    if request.method == 'POST':
        form = RepairRequestForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.author = request.user
            
            # --- НОВАЯ ЛОГИКА ---
            # Ищем клиента, привязанного к текущему пользователю
            client_profile, created = Client.objects.get_or_create(
                owner=request.user,
                defaults={
                    'full_name': request.user.username, # Или можно request.user.first_name
                    'phone': '', # Оставляем пустым, пользователь заполнит в профиле
                    'email': request.user.email
                }
            )
            obj.client = client_profile
            # --------------------
            
            obj.save()
            return HttpResponseRedirect('/repairs/?submitted=True')
    else:
        form = RepairRequestForm()
        if 'submitted' in request.GET:
            submitted = True
    return render(request, 'repairs/request_form.html', {
        'form': form,
        'submitted': submitted,
    })


class RequestList(LoginRequiredMixin, ListView):
    login_url = reverse_lazy('login')
    context_object_name = 'requests'
    template_name = 'repairs/request_list.html'

    def get_queryset(self):
        user = self.request.user
        # Если пользователь в группе "Мастер" или "Менеджер" (или суперюзер) — показываем ВСЕ заявки
        if user.groups.filter(name__in=['Мастер', 'Менеджер']).exists() or user.is_superuser:
            queryset = RepairRequest.objects.all()
        else:
            # Обычные клиенты видят только свои заявки
            queryset = RepairRequest.objects.filter(author=user)
            
        # Поиск и фильтрация
        q = self.request.GET.get('q')
        status_filter = self.request.GET.get('status')
        if q:
            queryset = queryset.filter(title__icontains=q)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        return queryset

from .models import Review
from .forms import ReviewForm
from django.shortcuts import redirect

class RequestDetail(LoginRequiredMixin, DetailView):
    login_url = reverse_lazy('login')
    context_object_name = 'request_obj'
    template_name = 'repairs/request_detail.html'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name__in=['Мастер', 'Менеджер']).exists() or user.is_superuser:
            return RepairRequest.objects.all()
        return RepairRequest.objects.filter(author=user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        context['comments'] = self.object.comments.all()
        
        # Добавляем форму отзыва, если заявка выполнена и отзыва еще нет
        if self.object.status in ['done', 'issued'] and not hasattr(self.object, 'review'):
            context['review_form'] = ReviewForm()
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        
        # Обработка комментария
        if 'comment_submit' in request.POST:
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.author = request.user
                comment.request = self.object
                comment.save()
                return HttpResponseRedirect(self.object.get_absolute_url())
        
        # Обработка отзыва
        elif 'review_submit' in request.POST:
            form = ReviewForm(request.POST)
            if form.is_valid():
                review = form.save(commit=False)
                review.author = request.user
                review.request = self.object
                review.save()
                return HttpResponseRedirect(self.object.get_absolute_url())

        return self.render_to_response(self.get_context_data(comment_form=CommentForm()))

from .models import Profile
from .forms import ProfileForm

class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = Profile
    form_class = ProfileForm
    template_name = 'repairs/profile.html'
    success_url = reverse_lazy('profile')

    def get_object(self, queryset=None):
        # Возвращаем профиль текущего пользователя
        return self.request.user.profile

from django.db.models import Avg

def home_view(request):
    total_completed = RepairRequest.objects.filter(status='done').count()
    avg_rating = Review.objects.aggregate(Avg('rating'))['rating__avg'] or 0
    total_clients = User.objects.count()
    
    context = {
        'total_completed': total_completed,
        'avg_rating': round(avg_rating, 1),
        'total_clients': total_clients,
    }
    return render(request, 'home.html', context)

class ReviewList(LoginRequiredMixin, ListView):
    model = Review
    template_name = 'repairs/review_list.html'
    context_object_name = 'reviews'
    ordering = ['-created_at'] # Сначала новые
    
    def get_queryset(self):
        return Review.objects.select_related('author', 'request').all()

class PriceListView(ListView):
    model = Price
    template_name = 'repairs/price_list.html'
    context_object_name = 'prices'
    
    def get_queryset(self):
        queryset = Price.objects.select_related('device_model', 'device_model__category').all()
        
        # Поиск по названию услуги или модели
        q = self.request.GET.get('q')
        if q:
            queryset = queryset.filter(
                models.Q(service_name__icontains=q) | 
                models.Q(device_model__name__icontains=q)
            )
        
        # Фильтр по категории
        category_id = self.request.GET.get('category')
        if category_id:
            queryset = queryset.filter(device_model__category_id=category_id)
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['search_query'] = self.request.GET.get('q', '')
        context['current_category'] = self.request.GET.get('category', '')
        return context