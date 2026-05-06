from django.shortcuts import get_object_or_404
from django.views.generic import TemplateView, DetailView
from django.template.response import TemplateResponse
from .models import Category, Product # Удалил Size
from django.db.models import Q

class IndexView(TemplateView):
    template_name = 'main/base.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_category'] = None
        return context

    def get(self, request, *args, **kwargs):
        context = self.get_context_data(**kwargs)
        if request.headers.get('HX-Request'):
            return TemplateResponse(request, 'main/home_content.html', context)
        return TemplateResponse(request, self.template_name, context)


class CatalogView(TemplateView):
    template_name = 'main/base.html' 

    FILTER_MAPPING = {
        'category': lambda queryset, value: queryset.filter(category__slug=value),
        'color': lambda queryset, value: queryset.filter(color__iexact=value),
        'min_price': lambda queryset, value: queryset.filter(price__gte=value),
        'max_price': lambda queryset, value: queryset.filter(price__lte=value),
        'type': lambda queryset, value: queryset.filter(product_type__iexact=value),
        'available': lambda queryset, value: queryset.filter(is_available=(value == '1')),
        'q': lambda queryset, value: queryset.filter(
            Q(name__icontains=value) | Q(description__icontains=value)
        ),
    }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category_slug = kwargs.get('category_slug')
        
        categories = Category.objects.all()
        products = Product.objects.all().order_by('name')
        current_category = None

        if category_slug:
            current_category = get_object_or_404(Category, slug=category_slug)
            products = products.filter(category=current_category)

        # Применяем фильтры
        filter_params = {}
        for param, filter_func in self.FILTER_MAPPING.items():
            value = self.request.GET.get(param)
            if value:
                products = filter_func(products, value)
                filter_params[param] = value
            else:
                filter_params[param] = ''

        context.update({
            'categories': categories,
            'products': products,
            'current_category': current_category,
            'filter_params': filter_params,
        })
        
        # Флаги для HTMX
        if self.request.GET.get('show_search') == 'true':
            context['show_search'] = True
        elif self.request.GET.get('reset_search') == 'true':
            context['reset_search'] = True
        
        return context

    def get(self, request, *args, **kwargs):
        context = self.get_context_data(**kwargs)
        if request.headers.get('HX-Request'):
            if context.get('show_search'):
                return TemplateResponse(request, 'main/search_input.html', context)
            elif context.get('reset_search'):
                return TemplateResponse(request, 'main/search_button.html', context)
            
            # Логика выбора шаблона для HTMX
            if request.GET.get('show_filters') == 'true':
                template = 'main/filter_modal.html'
            else:
                # ВАЖНО: заменил catalog.html на catalog_content.html 
                template = 'main/catalog_content.html' 
            return TemplateResponse(request, template, context)
        
        # ИСПРАВЛЕНО: было self.template, а нужно self.template_name
        return TemplateResponse(request, self.template_name, context)


class ProductDetailView(DetailView):
    model = Product
    template_name = 'main/base.html'
    context_object_name = 'product' # Хороший тон: явно указать имя объекта

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.object # У DetailView объект уже лежит в self.object
        context['categories'] = Category.objects.all()
        context['related_products'] = Product.objects.filter(
            category=product.category
        ).exclude(id=product.id)[:4]
        # ИСПРАВЛЕНО: передаем объект или слаг (лучше объект для консистентности)
        context['current_category'] = product.category 
        return context

    def get(self, request, *args, **kwargs):
        # self.get_object() вызывается автоматически внутри super().get() или родительских методов,
        # но для DetailView в get() мы должны установить self.object
        self.object = self.get_object()
        context = self.get_context_data(object=self.object)
        
        if request.headers.get('HX-Request'):
            return TemplateResponse(request, 'main/product_detail.html', context)
        return TemplateResponse(request, self.template_name, context)
