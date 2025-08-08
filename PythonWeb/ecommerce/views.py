from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, Product, Cart, CartItem, Order, OrderItem, Customer, Review
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib import messages
from .forms import RegisterForm, UserProfileForm, CustomerProfileForm, CustomPasswordChangeForm, ReviewForm
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from django.db import models
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.utils.crypto import get_random_string
from decimal import Decimal, InvalidOperation

def get_featured_products():
    """
    Get a list of featured products for display in the featured products section
    This function prioritizes products marked as featured in the admin panel
    """
    # First try to get products marked as featured in the admin panel
    featured_products = Product.objects.filter(featured=True, available=True).order_by('?')[:5]

    # If we don't have enough featured products, add some products with discount prices
    if featured_products.count() < 5:
        # Get the IDs of products we already have
        existing_ids = [p.id for p in featured_products]
        # Get additional discounted products excluding the ones we already have
        discounted_products = Product.objects.filter(
            discount_price__isnull=False,
            available=True
        ).exclude(id__in=existing_ids).order_by('?')[:5-featured_products.count()]

        # Add them to our featured products list
        featured_products = list(featured_products) + list(discounted_products)

    # If we still don't have enough, add some of the newest products
    if len(featured_products) < 5:
        # Get the IDs of products we already have
        existing_ids = [p.id for p in featured_products]
        # Get additional newest products excluding the ones we already have
        additional_products = Product.objects.filter(
            available=True
        ).exclude(id__in=existing_ids).order_by('-created')[:5-len(featured_products)]

        # Add them to our featured products list
        featured_products = featured_products + list(additional_products)

    return featured_products

def product_list(request):
    products = Product.objects.filter(available=True).order_by('-created')
    categories = Category.objects.all()
    error_message = None

    # Lọc theo danh mục
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)

    # Lọc theo badge
    badge = request.GET.get('badge')
    if badge:
        products = products.filter(badge=badge)

    # Lọc theo khoảng giá
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    try:
        min_price_decimal = Decimal(min_price) if min_price else None
        max_price_decimal = Decimal(max_price) if max_price else None
        if min_price_decimal is not None and min_price_decimal < 0:
            error_message = 'Giá từ phải lớn hơn hoặc bằng 0.'
        if max_price_decimal is not None and max_price_decimal < 0:
            error_message = 'Giá đến phải lớn hơn hoặc bằng 0.'
        if min_price_decimal is not None and max_price_decimal is not None and min_price_decimal > max_price_decimal:
            error_message = 'Giá từ phải nhỏ hơn hoặc bằng giá đến.'
        if not error_message:
            if min_price_decimal is not None:
                products = products.filter(price__gte=min_price_decimal)
            if max_price_decimal is not None:
                products = products.filter(price__lte=max_price_decimal)
    except (InvalidOperation, TypeError):
        error_message = 'Vui lòng nhập giá trị hợp lệ cho giá.'

    paginator = Paginator(products, 8)  # mỗi trang 8 sản phẩm
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Get featured products for the template
    featured_products = get_featured_products()

    return render(request, 'product/product.html', {
        'page_obj': page_obj,
        'featured_products': featured_products,
        'categories': categories,
        'selected_category': category_id,
        'selected_badge': badge,
        'min_price': min_price,
        'max_price': max_price,
        'error_message': error_message,
    })

def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    reviews = product.reviews.filter(active=True).order_by('-created')
    # Lấy các review có rating > 0
    valid_reviews = reviews.filter(rating__gt=0)
    review_count = valid_reviews.count()
    if review_count > 0:
        avg_rating = sum([r.rating for r in valid_reviews]) / review_count
        avg_rating = round(avg_rating, 1)
    else:
        avg_rating = 0
    # Get similar products from the same category
    similar_products = []
    if product.category:
        similar_products = Product.objects.filter(
            category=product.category,
            available=True
        ).exclude(id=product.id).order_by('-created')[:8]
    if len(similar_products) < 4:
        featured_products = get_featured_products()
        for featured in featured_products:
            if featured.id != product.id and featured not in similar_products:
                similar_products.append(featured)
                if len(similar_products) >= 8:
                    break
    if request.method == 'POST' and request.user.is_authenticated:
        from .forms import ReviewForm
        form = ReviewForm(request.POST)
        if form.is_valid():
            new_review = form.save(commit=False)
            # Lấy rating từ input hidden (POST), không lấy từ form.cleaned_data
            new_review.rating = int(request.POST.get('rating', 0))
            # Không cho phép rating < 1 hoặc > 5
            if new_review.rating < 1 or new_review.rating > 5:
                form.add_error('rating', 'Vui lòng chọn số sao hợp lệ (1-5).')
            else:
                new_review.product = product
                new_review.user = request.user
                new_review.save()
                return redirect('product_detail', id=id)
    else:
        from .forms import ReviewForm
        form = ReviewForm()
    return render(request, 'product/product_detail.html', {
        'product': product,
        'reviews': reviews,
        'review_count': review_count,
        'avg_rating': avg_rating,
        'form': form,
        'similar_products': similar_products
    })

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('/product')  # Trang sau khi đăng ký xong
    else:
        form = RegisterForm()
    return render(request, 'page/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('/product')
        else:
            messages.error(request, "Sai tài khoản hoặc mật khẩu")
    return render(request, 'page/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': 1, 'price': product.price}  # Gán giá khi tạo mới
    )
    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect(request.META.get('HTTP_REFERER', '/product'))


@login_required
def view_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()

    total = 0
    for item in cart_items:
        item.item_total = item.product.price * item.quantity
        total += item.item_total

    return render(request, 'product/cart.html', {
        'cart_items': cart_items,
        'total': total
    })

@login_required
def remove_from_cart(request, product_id):
    cart = get_object_or_404(Cart, user=request.user)
    CartItem.objects.filter(cart=cart, product_id=product_id).delete()
    return redirect('view_cart')

@require_POST
@login_required
def update_cart(request, product_id):
    action = request.POST.get('action')
    cart = get_object_or_404(Cart, user=request.user)
    cart_item = get_object_or_404(CartItem, cart=cart, product_id=product_id)

    if action == 'increase':
        cart_item.quantity += 1
    elif action == 'decrease':
        cart_item.quantity -= 1
        if cart_item.quantity <= 0:
            cart_item.delete()
            return redirect('view_cart')

    cart_item.save()
    return redirect('view_cart')

def category_products(request, category_name):
    category = get_object_or_404(Category, name=category_name)
    product_list = Product.objects.filter(category=category, available=True).order_by('-created')

    # Add pagination similar to product_list view
    paginator = Paginator(product_list, 8)  # mỗi trang 8 sản phẩm
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Get featured products for the template
    featured_products = get_featured_products()

    return render(request, 'product/product.html', {
        'page_obj': page_obj,
        'category': category,
        'featured_products': featured_products,
        'category_title': f'Danh mục: {category.name}'
    })


def search_products(request):
    query = request.GET.get('q')
    if query:
        # Enhanced search: look in both name and description
        product_list = Product.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        ).distinct()
    else:
        product_list = []

    # Add pagination similar to product_list view
    paginator = Paginator(product_list, 8)  # mỗi trang 8 sản phẩm
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Get featured products for the template
    featured_products = get_featured_products()

    # Count results for display
    result_count = product_list.count()

    return render(request, 'product/product.html', {
        'page_obj': page_obj,
        'query': query,
        'featured_products': featured_products,
        'category_title': f'Kết quả tìm kiếm: {query} ({result_count} sản phẩm)' if query else 'Tìm kiếm',
        'search_performed': bool(query)
    })

@login_required
def checkout_view(request):
    cart = get_object_or_404(Cart, user=request.user)
    cart_items = cart.items.select_related('product').all()

    if not cart_items.exists():
        messages.warning(request, "Giỏ hàng của bạn đang trống.")
        return redirect('view_cart')

    total = 0
    for item in cart_items:
        item.item_total = item.product.price * item.quantity
        total += item.item_total

    # Lấy thông tin khách hàng từ profile để pre-fill form
    customer, created = Customer.objects.get_or_create(user=request.user)

    if request.method == "POST":
        # Thông tin thanh toán từ form
        full_name = request.POST.get('full_name', '')
        shipping_address = request.POST.get('shipping_address', '')
        city = request.POST.get('city', '')
        district = request.POST.get('district', '')
        ward = request.POST.get('ward', '')
        phone = request.POST.get('phone', '')

        # Tạo địa chỉ đầy đủ
        full_address = f"{shipping_address}, {ward}, {district}, {city}"

        # Tạo mã đơn hàng ngẫu nhiên
        order_number = get_random_string(10).upper()

        # Cập nhật thông tin khách hàng nếu có thay đổi
        if full_name and full_name != customer.full_name:
            customer.full_name = full_name
        if phone and phone != customer.phone_number:
            customer.phone_number = phone
        if full_address and full_address != customer.address:
            customer.address = full_address
        customer.save()

        # Tạo Order
        order = Order.objects.create(
            user=request.user,
            customer=customer,
            order_number=order_number,
            shipping_address=full_address,
            billing_address=full_address,  # Sử dụng cùng địa chỉ cho billing
            phone=phone,
            status='pending',
            total=total
        )

        # Tạo các OrderItem tương ứng
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        # Xoá giỏ hàng sau khi đặt hàng
        cart.items.all().delete()

        return render(request, 'product/checkout_success.html', {
            'order_number': order.order_number,
            'order': order,
            'order_items': order.items.all()
        })

    # Chuẩn bị dữ liệu cho form
    user_data = {
        'full_name': customer.full_name if customer.full_name else request.user.get_full_name(),
        'email': request.user.email,
        'phone': customer.phone_number if customer.phone_number else '',
        'address': customer.address if customer.address else '',
    }

    return render(request, 'product/checkout.html', {
        'cart_items': cart_items,
        'total': total,
        'user_data': user_data
    })

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'product/order_list.html', {'orders': orders})

@login_required
def my_orders_view(request):
    # Get the user's customer profile
    customer, created = Customer.objects.get_or_create(user=request.user)

    # Get all orders associated with the user or their customer profile
    orders = Order.objects.filter(
        models.Q(user=request.user) | models.Q(customer=customer)
    ).order_by('-created_at')

    # Pagination
    paginator = Paginator(orders, 10)  # Show 10 orders per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'orders': page_obj,
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj,
    }

    return render(request, 'user/my_orders.html', context)


@login_required
@require_POST
def cancel_order_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status == 'pending':
        order.status = 'cancelled'
        order.save()
        messages.success(request, "Đơn hàng đã được hủy.")
    else:
        messages.warning(request, "Chỉ có thể hủy đơn hàng đang chờ xử lý.")
    return redirect('my_orders')


@login_required
def profile_view(request):
    # Get the user's customer profile
    customer, created = Customer.objects.get_or_create(user=request.user)

    # Get user's recent orders - tìm kiếm cả theo user và customer
    recent_orders = Order.objects.filter(
        models.Q(user=request.user) | models.Q(customer=customer)
    ).order_by('-created_at')[:5]

    # Get user's reviews
    user_reviews = Review.objects.filter(user=request.user).order_by('-created')[:3]

    context = {
        'customer': customer,
        'recent_orders': recent_orders,
        'user_reviews': user_reviews,
    }

    return render(request, 'user/profile.html', context)

@login_required
def edit_profile_view(request):
    # Get the user's customer profile
    customer, created = Customer.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, instance=request.user)
        customer_form = CustomerProfileForm(request.POST, instance=customer)

        if user_form.is_valid() and customer_form.is_valid():
            user_form.save()
            customer_form.save()
            messages.success(request, 'Thông tin cá nhân đã được cập nhật thành công!')
            return redirect('profile')
    else:
        user_form = UserProfileForm(instance=request.user)
        customer_form = CustomerProfileForm(instance=customer)

    context = {
        'user_form': user_form,
        'customer_form': customer_form,
    }

    return render(request, 'user/edit_profile.html', context)

@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            # Update the session with the new password hash
            update_session_auth_hash(request, user)
            messages.success(request, 'Mật khẩu của bạn đã được thay đổi thành công!')
            return redirect('profile')
        else:
            messages.error(request, 'Vui lòng sửa lỗi bên dưới.')
    else:
        form = CustomPasswordChangeForm(user=request.user)

    return render(request, 'user/change_password.html', {'form': form})


@login_required
def user_reviews_view(request):
    # Get all reviews by the user
    user_reviews = Review.objects.filter(user=request.user).select_related('product').order_by('-created')

    # Pagination
    paginator = Paginator(user_reviews, 6)  # Show 6 reviews per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'user_reviews': page_obj,
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj,
    }

    return render(request, 'user/user_reviews.html', context)

@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)

    # Only allow deletion if the review is not yet approved
    if not review.active and request.method == 'POST':
        review.delete()
        messages.success(request, 'Đánh giá đã được xóa thành công!')

    return redirect('user_reviews')


@login_required
def edit_order_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status != 'pending':
        messages.warning(request, "Chỉ có thể chỉnh sửa đơn hàng đang chờ xử lý.")
        return redirect('my_orders')

    if request.method == 'POST':
        order.shipping_address = request.POST.get('shipping_address')
        order.phone = request.POST.get('phone')
        order.save()
        messages.success(request, "Đã cập nhật thông tin đơn hàng.")
        return redirect('my_orders')

    return render(request, 'product/edit_order.html', {'order': order})

@login_required
def order_detail(request, order_id):
    # Get the order with the specified ID that belongs to the current user
    order = get_object_or_404(Order, id=order_id, user=request.user)

    # Get the user's customer profile
    customer, created = Customer.objects.get_or_create(user=request.user)

    # Get all items in the order
    order_items = order.items.select_related('product').all()

    context = {
        'order': order,
        'customer': customer,
        'order_items': order_items,
    }

    return render(request, 'user/order_detail.html', context)

@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if request.method == 'POST':
        if order.status == 'pending':
            # Thay vì xóa đơn hàng, chỉ cập nhật trạng thái thành 'cancelled'
            order.status = 'cancelled'
            order.save()
            messages.success(request, "Đơn hàng đã được hủy thành công.")
        else:
            messages.error(request, "Chỉ có thể hủy đơn hàng đang chờ xử lý.")

    # Nếu request đến từ trang chi tiết đơn hàng, quay lại trang đó
    if request.META.get('HTTP_REFERER') and 'order_detail' in request.META.get('HTTP_REFERER'):
        return redirect('order_detail', order_id=order_id)

    # Nếu không, quay lại trang danh sách đơn hàng
    return redirect('my_orders')

