from .models import CartItem
from .views import _cart_id



def counter(request):
    cart_count = 0
    if 'admin' in request.path:
        return {}

    try:
        cart_items = CartItem.objects.filter(cart__cart_id=_cart_id(request))
        for item in cart_items:
            cart_count += item.quantity
    except:
        cart_count = 0

    return dict(cart_count=cart_count)
