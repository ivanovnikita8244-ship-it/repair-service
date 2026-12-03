from django.contrib import admin
from .models import Category, Client, RepairRequest, DeviceModel, Price, Comment, Review

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'icon')
    search_fields = ('name',)

@admin.register(DeviceModel)
class DeviceModelAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)

@admin.register(Price)
class PriceAdmin(admin.ModelAdmin):
    list_display = ('id', 'device_model', 'service_name', 'price', 'duration')
    list_filter = ('device_model__category', 'device_model')
    search_fields = ('service_name',)

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'phone', 'email')
    search_fields = ('full_name', 'phone')

@admin.register(RepairRequest)
class RepairRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'device_model', 'client', 'status', 'priority', 'submitted')
    list_filter = ('status', 'priority', 'category', 'submitted')
    search_fields = ('title', 'description', 'client__full_name')
    readonly_fields = ('submitted',)
    list_editable = ('status', 'priority')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'request', 'author', 'rating', 'created_at')
    list_filter = ('rating',)

admin.site.register(Comment)