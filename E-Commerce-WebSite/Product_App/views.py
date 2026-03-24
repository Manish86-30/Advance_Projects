from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category, Variation, VariationManager, ReviewRating
from Cart_App.models import Cart, CartItem
from .models import Product, ReviewRating, ProductImage
from django.db.models import Q
from Cart_App.views import _cart_id
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.http import HttpResponse
from .forms import ReviewForm
from django.contrib import messages
from Order_App.models import OrderProduct

from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from .models import Product, Category, Contact, NewsletterSubscriber, FAQ



def home(request, category_slug=None):
    categories = None
    products = None

    if category_slug != None:
        categories = get_object_or_404(Category, slug=category_slug)
        products = Product.objects.filter(category=categories, is_available=True)
        paginator = Paginator(products, 1)
        page = request.GET.get('page')
        paged_products = paginator.get_page(page)
        product_count = products.count()
    else:
        products = Product.objects.all().filter(is_available=True).order_by('id')
        paginator = Paginator(products, 6)
        page = request.GET.get('page')
        paged_products = paginator.get_page(page)
        product_count = products.count()

    context = {
        'products': paged_products,
        'product_count': product_count,
        
    }
    
    return render(request, 'categories.html', context)




# Product


from django.db.models import Avg
from django.shortcuts import get_object_or_404, render

def product_detail(request, category_slug, product_slug):

    single_product = get_object_or_404(
        Product.objects.select_related('category'),
        category__slug=category_slug,
        slug=product_slug
    )

    cart_id = _cart_id(request)

    in_cart = CartItem.objects.filter(
        cart__cart_id=cart_id,
        product=single_product
    ).exists()

    orderproduct = False
    if request.user.is_authenticated:
        orderproduct = OrderProduct.objects.filter(
            user=request.user,
            product=single_product,
            ordered=True
        ).exists()

    reviews = ReviewRating.objects.filter(
        product=single_product,
        status=True
    )

    product_gallery = ProductImage.objects.filter(
        product=single_product
    )

    # ✅ Correct average rating calculation
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']

    if avg_rating is None:
        avg_rating = 0

    context = {
        'single_product': single_product,
        'in_cart': in_cart,
        'orderproduct': orderproduct,
        'reviews': reviews,
        'product_gallery': product_gallery,
        'avg_rating': float(avg_rating),
    }

    return render(request, 'single.html', context)




# Category_Products

def category_products(request, slug=None):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category).prefetch_related('variation_set')

    # ---------------- FILTERS ---------------- #

    sizes = request.GET.get('size')
    colors = request.GET.get('color')


    if colors:
        colors = [c for c in colors.split(',') if c]
        
    if sizes:
        sizes = [s for s in sizes.split(',') if s]
    else:
        sizes = None
        

    if sizes:
        products = products.filter(
            variation__variation_category='size',
            variation__variation_value__in=sizes
        ).distinct()

    if colors:
        products = products.filter(
            variation__variation_category='color',
            variation__variation_value__in=colors
        ).distinct()


    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if min_price and max_price:
        try:
            min_price = float(min_price)
            max_price = float(max_price)

            products = products.filter(
                price__gte=min_price,
                price__lte=max_price
            )
        except ValueError:
            pass

    products = products.distinct()

    # ---------------- SORTING ---------------- #

    sort = request.GET.get('sort', 'default')

    if sort == 'price':
        products = products.order_by('price')
        current_sort = "Price"
    elif sort == 'name':
        products = products.order_by('product_name')
        current_sort = "Product Name"
    else:
        current_sort = "Default Sorting"

    # ---------------- PAGINATION ---------------- #

    show = request.GET.get('show', 6)
    try:
        show = int(show)
    except:
        show = 6

    paginator = Paginator(products, show)
    page = request.GET.get('page')
    products = paginator.get_page(page)

    # ---------------- EXTRA DATA ---------------- #

    categories = Category.objects.all()

    context = {
        "products": products,
        "category": category,
        "categories": categories,
        "current_sort": current_sort,
        "sizes": sizes or [],
        "colors": colors or [],
        "min_price": "min_price",
        "max_price": "max_price",
        "show": "show"
    }

    return render(request, 'categories.html', context)



# Product Search

def search(request):

    products = Product.objects.all().order_by('-created_date')

    keyword = request.GET.get('keyword')

    if keyword:
        products = products.filter(
            Q(product_name__icontains=keyword) |
            Q(description__icontains=keyword)
        )

    # Price filters
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if min_price:
        products = products.filter(price__gte=min_price)

    if max_price:
        products = products.filter(price__lte=max_price)

    product_count = products.count()

    # Pagination
    paginator = Paginator(products, 6)   # 6 products per page
    page = request.GET.get('page')
    paged_products = paginator.get_page(page)

    context = {
        'products': paged_products,
        'product_count': product_count,
    }

    return render(request, 'store/store.html', context)




# Reviews


def submit_review(request, product_id):
    url = request.META.get('HTTP_REFERER')

    if not request.user.is_authenticated:
        messages.error(request, "Please login first")
        return redirect(url)

    product = get_object_or_404(Product, id=product_id)

    try:
        review = ReviewRating.objects.get(
            user=request.user,
            product=product
        )
        form = ReviewForm(request.POST, instance=review)
        messages.success(request, "Review updated successfully")
    except ReviewRating.DoesNotExist:
        form = ReviewForm(request.POST)
        messages.success(request, "Review submitted successfully")

    if form.is_valid():
        data = form.save(commit=False)
        data.product = product
        data.user = request.user
        data.ip = request.META.get('REMOTE_ADDR')
        data.save()

    return redirect(url)




# NewletterSubscriber

def subscribe_newsletter(request):
    if request.method == "POST":
        email = request.POST.get("email")

        if email:
            if not NewsletterSubscriber.objects.filter(email=email).exists():
                NewsletterSubscriber.objects.create(email=email)
                messages.success(request, "Subscribed successfully!")
            else:
                messages.info(request, "You are already subscribed.")

        return redirect(request.META.get('HTTP_REFERER', '/'))

    return render(request, "index.html")



# Contact

def contact_view(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        website = request.POST.get("website")
        message = request.POST.get("message")

        # Save to database
        Contact.objects.create(
            name=name,
            email=email,
            website=website,
            message=message
        )

        messages.success(request, "Message sent successfully!")

    return render(request, "contact.html")



# FAQ

def faq_view(request):
    faqs = FAQ.objects.filter(is_active=True).order_by('category')
    return render(request, 'faqs.html', {'faqs': faqs})


# About

def about_view(request):
    return render(request, 'about.html')

