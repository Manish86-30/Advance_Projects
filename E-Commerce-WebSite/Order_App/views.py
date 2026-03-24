from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import Order, OrderProduct, Payment
from Cart_App.models import CartItem
from Product_App.models import Product
from .forms import OrderForm
import json



def place_order(request):
    cart_items = CartItem.objects.filter(user=request.user)

    if cart_items.count() == 0:
        return redirect('index')

    total = 0
    quantity = 0

    for item in cart_items:
        total += item.product.price * item.quantity
        quantity += item.quantity

    gst = (2 * total) / 100
    grand_total = total + gst

    if request.method == "POST":
        form = OrderForm(request.POST)

        if form.is_valid():
            order = Order()
            order.user = request.user
            order.first_name = form.cleaned_data['first_name']
            order.last_name = form.cleaned_data['last_name']
            order.phone = form.cleaned_data['phone']
            order.email = form.cleaned_data['email']
            order.address_line_1 = form.cleaned_data['address_line_1']
            order.address_line_2 = form.cleaned_data['address_line_2']
            order.country = form.cleaned_data['country']
            order.state = form.cleaned_data['state']
            order.city = form.cleaned_data['city']
            order.order_total = grand_total
            order.gst = gst
            order.save()

            return render(request, "order/payments.html", {
                "order": order,
                "cart_items": cart_items,
                "total": total,
                "gst": gst,
                "grand_total": grand_total
            })

    return redirect('checkout')



def payments(request):
    body = json.loads(request.body)

    order = Order.objects.get(order_number=body['orderID'], is_ordered=False)

    payment = Payment(
        user=request.user,
        payment_id=body['transID'],
        payment_method=body['payment_method'],
        amount_paid=order.order_total,
        status=body['status'],
    )
    payment.save()

    order.payment = payment
    order.is_ordered = True
    order.save()

    cart_items = CartItem.objects.filter(user=request.user)

    for item in cart_items:

        orderproduct = OrderProduct()
        orderproduct.order_id = order.id
        orderproduct.payment = payment
        orderproduct.user = request.user
        orderproduct.product = item.product
        orderproduct.quantity = item.quantity
        orderproduct.product_price = item.product.price
        orderproduct.ordered = True
        orderproduct.save()

        product = Product.objects.get(id=item.product.id)
        product.stock -= item.quantity
        product.save()

    CartItem.objects.filter(user=request.user).delete()

    return JsonResponse({
        "order_number": order.order_number,
        "transID": payment.payment_id
    })



def order_complete(request):
    order_number = request.GET.get('order_number')
    payment_id = request.GET.get('payment_id')

    order = Order.objects.get(order_number=order_number)
    ordered_products = OrderProduct.objects.filter(order_id=order.id)
    payment = Payment.objects.get(payment_id=payment_id)

    subtotal = 0
    for i in ordered_products:
        subtotal += i.product_price * i.quantity

    context = {
        "order": order,
        "ordered_products": ordered_products,
        "order_number": order.order_number,
        "payment": payment,
        "subtotal": subtotal
    }

    return render(request, "order/order_complete.html", context)