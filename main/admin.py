
from django.contrib import admin
from .models import Category, Product, ProductImage

# Позволяет добавлять картинки прямо на странице товара
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1 # Сколько пустых полей для новых фото выводить сразу

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)} # Автозаполнение слага при вводе имени

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'product_type', 'category', 'price', 'stock', 'is_available']
    list_filter = ['is_available', 'category', 'created_at']
    search_fields = ['name', 'product_type', 'description']
    list_editable = ['price', 'stock', 'is_available'] # Можно менять прямо в списке
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline] # Добавляем галерею внутрь товара

# Если хочешь видеть картинки отдельно, можешь раскомментировать:
# admin.site.register(ProductImage)


# Register your models here.
