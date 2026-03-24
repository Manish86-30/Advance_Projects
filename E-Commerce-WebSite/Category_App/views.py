from django.shortcuts import render, get_object_or_404
from Category_App.models import Category
from Product_App.models import Product





def products_by_category(request, category_slug=None):
    categories = None
    products = None

    if category_slug != None:
        categories = get_object_or_404(Category, slug=category_slug)
        products = Product.objects.filter(category=categories, is_available=True)
    else:
        products = Product.objects.all().filter(is_available=True)

    context = {
        'products': products,
        'categories': categories,
    }

    return render(request, 'index.html', context)