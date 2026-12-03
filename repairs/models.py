from django.db import models
from django.contrib.auth.models import User

# --- 1. Категории (Девайсы) ---
class Category(models.Model):
    name = models.CharField("Название категории", max_length=60)
    description = models.TextField("Описание категории", blank=True, null=True)
    icon = models.CharField("Иконка (эмодзи)", max_length=10, default="🛠️") # Для красоты на сайте

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name


# --- 2. Модели устройств (по 5 штук на категорию) ---
class DeviceModel(models.Model):
    category = models.ForeignKey(Category, verbose_name="Категория", on_delete=models.CASCADE, related_name='models')
    name = models.CharField("Название модели", max_length=100) # Например, iPhone 13
    
    class Meta:
        verbose_name = "Модель устройства"
        verbose_name_plural = "Модели устройств"

    def __str__(self):
        return f"{self.category.name} - {self.name}"


# --- 3. Прайс-лист услуг ---
class Price(models.Model):
    device_model = models.ForeignKey(DeviceModel, verbose_name="Модель устройства", on_delete=models.CASCADE, related_name='prices')
    service_name = models.CharField("Название услуги", max_length=150) # Например, Замена экрана
    price = models.DecimalField("Цена (руб.)", max_digits=10, decimal_places=2)
    duration = models.CharField("Срок выполнения", max_length=50, default="1-2 дня")

    class Meta:
        verbose_name = "Услуга (Прайс)"
        verbose_name_plural = "Прайс-лист"

    def __str__(self):
        return f"{self.device_model.name} | {self.service_name} ({self.price} р.)"


# --- 4. Клиенты (оставляем без изменений) ---
class Client(models.Model):
    full_name = models.CharField("ФИО клиента", max_length=100)
    phone = models.CharField("Телефон", max_length=30)
    email = models.EmailField("Электронная почта", blank=True)

    owner = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Владелец (Пользователь)")

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"

    def __str__(self):
        return self.full_name


# --- 5. Заявки на ремонт (ДОПОЛНЯЕМ) ---
class RepairRequest(models.Model):
    STATUS_CHOICES = [
        ('new', '1. Новая'),
        ('diagnostics', '2. Диагностика'),
        ('waiting_parts', '3. Ожидание запчастей'),
        ('in_progress', '4. В работе'),
        ('done', '5. Выполнена'),
        ('issued', '6. Выдано клиенту'),
    ]
    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('normal', 'Обычный'),
        ('urgent', 'Срочно'),
    ]

    title = models.CharField("Краткое описание", max_length=100)
    description = models.TextField("Подробности поломки")
    category = models.ForeignKey(Category, verbose_name="Категория техники", on_delete=models.CASCADE)
    device_model = models.ForeignKey(DeviceModel, verbose_name="Модель устройства", on_delete=models.SET_NULL, null=True, blank=True) # НОВОЕ ПОЛЕ
    client = models.ForeignKey(Client, verbose_name="Клиент", on_delete=models.CASCADE)
    status = models.CharField("Статус", max_length=20, choices=STATUS_CHOICES, default='new')
    priority = models.CharField("Приоритет", max_length=20, choices=PRIORITY_CHOICES, default='normal')
    submitted = models.DateField("Дата подачи", auto_now_add=True)
    author = models.ForeignKey(User, verbose_name="Автор (Пользователь)", on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        verbose_name = "Заявка на ремонт"
        verbose_name_plural = "Заявки на ремонт"
        ordering = ['-submitted'] # Сначала новые

    def __str__(self):
        return f"{self.id} — {self.title}"

    def get_absolute_url(self):
        return f"/repairs/{self.pk}/"


# --- 6. Комментарии (оставляем) ---
class Comment(models.Model):
    request = models.ForeignKey(RepairRequest, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField("Текст комментария")
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"
        ordering = ['created_at']

    def __str__(self):
        return f"Комментарий от {self.author.username} к заявке {self.request.id}"


# --- 7. Отзывы и рейтинг ---
class Review(models.Model):
    request = models.OneToOneField(RepairRequest, verbose_name="Заявка", on_delete=models.CASCADE, related_name='review')
    author = models.ForeignKey(User, verbose_name="Автор отзыва", on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField("Оценка (1-5)")
    text = models.TextField("Текст отзыва")
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    def __str__(self):
        return f"Отзыв к заявке {self.request.id} (Оценка: {self.rating})"

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    avatar = models.ImageField("Аватар", upload_to='avatars/', blank=True, null=True)
    phone = models.CharField("Телефон", max_length=30, blank=True)
    address = models.CharField("Адрес", max_length=255, blank=True)

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"

    def __str__(self):
        return f"Профиль {self.user.username}"

from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()