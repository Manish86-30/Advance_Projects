from django.shortcuts import render, redirect, get_object_or_404
from .forms import RegistrationForm, LoginForm, UserForm, UserProfile, UserProfileForm
from .models import Account, UserProfile
from Order_App.models import Order, OrderProduct
from Product_App.models import Product
from django.contrib import messages, auth
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages


from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


# Verification email
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import EmailMessage


#from carts.views import _cart_id
from Cart_App.models import Cart, CartItem
import requests
from Category_App.models import Category



# Index Page

def index(request):
    products = Product.objects.all().filter(is_available=True)
    categories = Category.objects.all()

    context = {
        'products': products,
        'categories': categories,
    }

    return render(request, 'index.html', context)



# Accounts Page

def accounts(request):
    if request.method == "POST":
        action = request.POST.get('action')

        # ===== REGISTER =====
        if action == "register":
            first_name = request.POST.get("first_name")
            last_name = request.POST.get("last_name")
            email = request.POST.get("email")
            password = request.POST.get("password")
            confirm_password = request.POST.get("confirm_password")

            if password != confirm_password:
                messages.error(request, "Passwords do not match")
                return redirect('/accounts/?action=register')

            if Account.objects.filter(email=email).exists():
                messages.error(request, "Email already exists")
                return redirect('/accounts/?action=register')

            username = email.split("@")[0]

            user = Account.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            messages.success(request, "Account created successfully")
            return redirect('/accounts/?action=login')

        # ===== LOGIN =====
        elif action == "login":
            email = request.POST.get("email")
            password = request.POST.get("password")

            # IMPORTANT: email login
            user = authenticate(request, email=email, password=password)

            if user is not None:
                login(request, user)
                return redirect('index')
            else:
                messages.error(request, "Invalid credentials")
                return redirect('/accounts/?action=login')

    return render(request, 'register.html')




# Logout Page

@login_required(login_url = 'login')
def logout(request):
    auth.logout(request)
    return redirect('/')



# Profile Page

@login_required(login_url='login')
def edit_profile(request):
    userprofile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=userprofile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profile updated successfully")
            return redirect('profile')
        else:
            messages.error(request, "Please correct the errors below")
    else:
        user_form = UserForm(instance=request.user)
        profile_form = UserProfileForm(instance=userprofile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'userprofile': userprofile,  # Important for template
    }
    return render(request, 'accounts/edit_profile.html', context)



# Order 

@login_required(login_url='login')
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user,
        is_ordered=True
    ).order_by('-created_at')

    context = {
        'orders': orders,
    }

    return render(request, 'accounts/my_orders.html', context)



# Order Details

@login_required(login_url='login')
def order_detail(request, order_id):

    order = get_object_or_404(Order, order_number=order_id, user=request.user)

    order_products = OrderProduct.objects.filter(order=order)

    subtotal = sum(item.product_price * item.quantity for item in order_products)

    context = {
        'order': order,
        'order_detail': order_products,
        'subtotal': subtotal,
    }

    return render(request, 'accounts/order_detail.html', context)



# Password Change Page

@login_required
def password_page(request):
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if not current_password or not new_password or not confirm_password:
            messages.error(request, "All fields are required.")
            return redirect('password_change')

        if not request.user.check_password(current_password):
            messages.error(request, "Current password is incorrect.")
            return redirect('password_change')

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('password_change')

        try:
            validate_password(new_password, request.user)

            request.user.set_password(new_password)
            request.user.save()

            # 🔴 Logout user after password change
            logout(request)

            messages.success(request, "Password changed successfully. Please log in again.")
            return redirect('accounts')

        except ValidationError as e:
            for error in e:
                messages.error(request, error)

    return render(request, "accounts/change_password.html")
































"""
# Register Page

def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            first_name = form.cleaned_data["first_name"]
            last_name = form.cleaned_data["last_name"]
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]
            confirm_password = form.cleaned_data["confirm_password"]

            # Password check
            if password != confirm_password:
                form.add_error("confirm_password", "Passwords do not match")
                return render(request, "account.html", {"form": form})

            # Check email
            if Account.objects.filter(email=email).exists():
                messages.error(request, "Email already registered")
                return redirect("account")

            username = email.split("@")[0]

            # Create user
            user = Account.objects.create_user(
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email,
                password=password
            )

            # Create profile
            UserProfile.objects.create(
                user=user,
                profile_picture="default/default-user.png"
            )

            messages.success(request, "Registration successful")
            return redirect('/accounts/?action=login')

    else:
        form = RegistrationForm()

    return render(request, "register.html", {"form": form})


# Login Page


def login_page(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')

            user = authenticate(request, email=email, password=password)

            if user is not None:
                login(request, user)
                return redirect('index')
            else:
                messages.error(request, "Invalid login credentials")
                return redirect('/accounts/?action=login')
    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})

"""