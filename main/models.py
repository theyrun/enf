from django.db import models

# Create your models here.
from django.db import models
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)
    product_type = models.CharField(max_length=100)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    color = models.CharField(max_length=50)
    
    main_image = models.ImageField(upload_to='products/main/')
    
    # Количество товара на складе
    stock = models.PositiveIntegerField(default=0)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        
        # Логика: если товара 0, он автоматически становится "недоступным"
        if self.stock == 0:
            self.is_available = False
        else:
            self.is_available = True
            
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product_type} {self.name} ({self.stock} items)"

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='images')
    image = models.ImageField(upload_to='products/extra/')
