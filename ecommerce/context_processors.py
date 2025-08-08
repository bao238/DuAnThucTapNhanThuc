from .models import Category, Cart, CartItem

def categories_processor(request):
    """
    Context processor that provides all categories to all templates
    """
    categories = Category.objects.all()
    return {'all_categories': categories}


def cart_count_processor(request):
    """
    Context processor that provides cart item count for the current user
    """
    cart_count = 0
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.get(user=request.user)
            cart_count = CartItem.objects.filter(cart=cart).count()
        except Cart.DoesNotExist:
            cart_count = 0
    return {'cart_count': cart_count}
