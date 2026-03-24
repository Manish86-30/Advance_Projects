from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.views import View
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .models import customregistration, customlogin
from .forms import CustomerRegistrationForm, CustomerProfileForm, LoginForm
from .models import Product, Customer, Cart, OrderPlaced
from django.http import JsonResponse
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
import requests
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import auth
import json
from django.http import JsonResponse




class ProductView(View):
    def get(self, request):
        mobile = Product.objects.filter(category='M')
        laptop = Product.objects.filter(category='L')
        topwear = Product.objects.filter(category='TW')
        bottomwear = Product.objects.filter(category='BW')

        totalitems = 0
        if request.user.is_authenticated:
            totalitems = Cart.objects.filter(user=request.user).count()
        return render(request, 'app/home.html', {'mobile': mobile, 'laptop': laptop, 'topwear': topwear, 'bottomwear': bottomwear, 'totalitems': totalitems})


class ProductDetailView(View):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)

        item_already_in_cart = False
        totalitems = 0   # default value

        if request.user.is_authenticated:
            item_already_in_cart = Cart.objects.filter(
                product=product,
                user=request.user
            ).exists()

            totalitems = Cart.objects.filter(user=request.user).count()

        return render(request, 'app/productdetail.html', {
            'product': product,
            'item_already_in_cart': item_already_in_cart,
            'totalitems': totalitems
        })


class MobileView(View):
    def get(self, request, data=None):
        mobiles = Product.objects.filter(category='M')

        if data in ['redmi', 'samsung', 'apple', 'xiaomi']:
            brand = data.replace('-', ' ').title()
            mobiles = mobiles.filter(brand=brand)
            
        elif data == 'below':
            mobiles = mobiles.filter(discounted_price__lt=30000)

        elif data == 'above':
            mobiles = mobiles.filter(discounted_price__gt=30000)

        # calculate discount percent for all cases
        for mobile in mobiles:
            if mobile.discounted_price < mobile.selling_price:
                mobile.discount_percent = round(
                    (mobile.selling_price - mobile.discounted_price)
                    / mobile.selling_price * 100
                )
            else:
                mobile.discount_percent = 0

        return render(request, 'app/mobile.html', {
            'products': mobiles,
            'category': 'Mobile',
            'filter': data
        })

    
class LaptopView(View):
    def get(self, request, data=None):
        laptops = Product.objects.filter(category='L')

        if data in ['dell', 'hp', 'lenovo', 'asus', 'mac-book', 'mi-laptop']:
            brand = data.replace('-', ' ')
            laptops = laptops.filter(brand__iexact=brand)

        elif data == 'low-to-high':
            laptops = laptops.filter(discounted_price__lt=30000)
            
        elif data == 'high-to-low':
            laptops = laptops.filter(discounted_price__gt=30000)

        for laptop in laptops:
            if laptop.discounted_price < laptop.selling_price:
                laptop.discount_percent = round(
                    (laptop.selling_price - laptop.discounted_price)
                    / laptop.selling_price * 100
                )
            else:
                laptop.discount_percent = 0

        return render(request, 'app/laptop.html', {
            'products': laptops,
            'category': 'Laptop',
            'filter': data
        })


class TopWearView(View):
    def get(self, request, data=None):
        # Filter products by Top Wear category
        topwear = Product.objects.filter(category='TW')

        # Brand filtering
        if data in ['shirt', 't-shirt']:
            brand = data.replace('-', ' ').title()
            topwear = topwear.filter(brand=brand)

        # Price sorting
        elif data == 'low-to-high':
            topwear = topwear.order_by('discounted_price')
        elif data == 'high-to-low':
            topwear = topwear.order_by('-discounted_price')

        # Pre-calculate discount percentages
        for item in topwear:
            if item.discounted_price < item.selling_price:
                item.discount_percent = round(
                    (item.selling_price - item.discounted_price) / item.selling_price * 100
                )
            else:
                item.discount_percent = 0

        # Render template
        return render(request, 'app/top-wear.html', {
            'products': topwear,
            'category': 'Top Wear',
            'filter': data
        })
    

class BottomWearView(View):
    def get(self, request, data=None):
        bottomwear = Product.objects.filter(category='BW')

        # Brand filtering
        if data in ['jeans','trousers','casuals']:
            brand = data.replace('-', ' ').title()
            bottomwear = bottomwear.filter(brand=brand)

        # Price sorting
        elif data == 'low-to-high':
            bottomwear = bottomwear.order_by('discounted_price')
        elif data == 'high-to-low':
            bottomwear = bottomwear.order_by('-discounted_price')

        # Exclude invalid products (optional)
        bottomwear = bottomwear.exclude(pk__isnull=True)

        # Pre-calculate discount percentage
        for item in bottomwear:
            if item.discounted_price < item.selling_price:
                item.discount_percent = round(
                    (item.selling_price - item.discounted_price) / item.selling_price * 100
                )
            else:
                item.discount_percent = 0

        return render(request, 'app/bottom-wear.html', {
            'products': bottomwear,
            'category': 'Bottom Wear',
            'filter': data
        })



class CustomerRegistrationView(View):
    def get(self, request):
        form = CustomerRegistrationForm()
        return render(request, 'app/registration.html', {'form': form})

    def post(self, request):
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successfully')
            return redirect('login')
        return render(request, 'app/registration.html', {'form': form})

"""

class LoginView(View):
    def get(self, request):
        forms = LoginForm()
        return render(request, 'app/login.html', {'forms': forms})

    def post(self, request):
        forms = LoginForm(request.POST)
        if forms.is_valid():
            username = forms.cleaned_data.get('username')
            password = forms.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, 'Login successful')
                return redirect('profile')
            else:
                messages.error(request, 'Invalid email or password')
        return render(request, 'app/login.html', {'forms': forms})

"""


@method_decorator(login_required, name='dispatch')
class LogoutView(View):
    def get(self, request):
        auth.logout(request)
        return redirect('/')


@method_decorator(login_required, name='dispatch')
class ProfileView(View):
    def get(self, request):
        form = CustomerProfileForm()

        totalitems = 0
        if request.user.is_authenticated:
            totalitems = Cart.objects.filter(user=request.user).count()
        return render(request, 'app/profile.html', {'form': form, 'totalitems': totalitems})

    def post(self, request):
        form = CustomerProfileForm(request.POST)
        if form.is_valid():
            usr = request.user
            name = form.cleaned_data['name']
            locality = form.cleaned_data['locality']
            city = form.cleaned_data['city']
            state = form.cleaned_data['state']
            zipcode = form.cleaned_data['zipcode']
            reg = Customer(user=usr, name=name, locality=locality, city=city, state=state, zipcode=zipcode)
            reg.save()
            messages.success(request, 'Profile Updated Successfully')
        return render(request, 'app/profile.html', {'form': form})


@method_decorator(login_required, name='dispatch')
class AddressView(View):
    def get(self, request):
        address = Customer.objects.filter(user=request.user)
        return render(request, 'app/address.html', {'address': address})


@method_decorator(login_required, name='dispatch')
class AddtoCartView(View):
    def get(self, request):
        user = request.user
        product_id = request.GET.get('pro_id')
        product = Product.objects.get(id=product_id)
        Cart(user=user, product=product).save()
        return redirect('showcart')


@method_decorator(login_required, name='dispatch')
class ShowCartView(View):
    def get(self, request):
        if request.user.is_authenticated:
            user = request.user
            carts = Cart.objects.filter(user=user)
            amount = 0.0
            shipping_amount = 110.0
            total_amount = 0.0
            cart_product = [p for p in Cart.objects.all() if p.user == user]
            if cart_product:
                for p in cart_product:
                    tempamount = (p.quantity * p.product.discounted_price)
                    amount += tempamount
                    totalamount = amount + shipping_amount
                    return render(request, 'app/addtocart.html', {'carts': carts, 'totalamount': totalamount, 'amount': amount})
            else:
                return render(request, 'app/emptycart.html')



def plus_cart(request):
    if request.method == "GET":
        prod_id = request.GET['prod_id']
        cart = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
        cart.quantity += 1
        cart.save()

        amount = 0.0
        shipping_amount = 70.0
        cart_product = [p for p in Cart.objects.all() if p.user == request.user]
        for p in cart_product:
            tempamount = (p.quantity * p.product.discounted_price)
            amount += tempamount
            
            data = {
                'quantity': cart.quantity,
                'amount': amount,
                'totalamount': amount + shipping_amount
                }
        return JsonResponse(data)


def minus_cart(request):
    if request.method == "GET":
        prod_id = request.GET.get('prod_id')
        try:
            cart = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
        except Cart.DoesNotExist:
            return JsonResponse({"error": "Cart item not found"}, status=404)

        if cart.quantity > 1:
            cart.quantity -= 1
            cart.save()
        else:
            cart.delete()


        amount = 0.0
        shipping_amount = 70.0
        cart_products = Cart.objects.filter(user=request.user)

        for p in cart_products:
            amount += p.quantity * p.product.discounted_price

        data = {
            "amount": amount,
            "totalamount": amount + shipping_amount,
            "quantity": sum(p.quantity for p in cart_products),
        }
        return JsonResponse(data)


def remove_cart(request):
    if request.method == "GET":
        prod_id = request.GET['prod_id']
        cart = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
        cart.delete()

        amount = 0.0
        shipping_amount = 70.0
        cart_product = [p for p in Cart.objects.all() if p.user == request.user]
        for p in cart_product:
            tempamount = (p.quantity * p.product.discounted_price)
            amount += tempamount
            
            
            data = {
                'quantity': cart.quantity,
                'amount': amount,
                'totalamount': amount + shipping_amount
                }
        return JsonResponse(data)


@method_decorator(login_required, name='dispatch')
class CheckoutView(View):
    def get(self, request):
        user = request.user
        add = Customer.objects.filter(user=user)
        cart_items = Cart.objects.filter(user=user)
        amount = 0.0
        shipping_amount = 110.0
        totalamount = 0.0
        cart_product = [p for p in Cart.objects.all() if p.user == request.user]
        if cart_product:
            for p in cart_product:
                tempamount = (p.quantity * p.product.discounted_price)
                amount += tempamount
            totalamount = amount + shipping_amount
        return render(request, 'app/checkout.html', {'add': add, 'totalamount': totalamount, 'cart_items': cart_items})



@method_decorator(login_required, name='dispatch')
class PaymentdoneView(View):
    def get(self, request):
        custid = request.GET.get("custid")

        if not custid:
            return redirect("checkout")

        customer = get_object_or_404(
            Customer,
            id=custid,
            user=request.user
        )

        cart_items = Cart.objects.filter(user=request.user)

        for item in cart_items:
            OrderPlaced.objects.create(
                user=request.user,
                customer=customer,
                product=item.product,
                quantity=item.quantity
            )
            item.delete()

        return redirect("orders")
    

@method_decorator(login_required, name='dispatch')
class OrdersView(LoginRequiredMixin, View):
    def get(self, request):
        orders = OrderPlaced.objects.filter(user=request.user)
        return render(request, 'app/orders.html', {'orders': orders})
    

def product_search(request):
    query = request.GET.get('q', '')
    if query:
        results = Product.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(brand__icontains=query)
        )
    else:
        results = []

    return render(request, 'app/search_results.html', {
        'results': results,
        'query': query
    })



def empty(request):
    return render(request, 'app/emptycart.html')

def about(request):
    return render(request, 'app/about.html')

def buynow(request):
    return render(request, 'app/buynow.html')