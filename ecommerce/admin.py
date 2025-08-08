from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, ProductImage, Order, OrderItem, Cart, CartItem, Review

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'price', 'discount_price', 'stock', 'available', 'featured', 'badge', 'created')
    list_filter = ('category', 'available', 'featured', 'badge', 'created')
    search_fields = ('name', 'description')
    list_editable = ('price', 'discount_price', 'stock', 'available', 'featured', 'badge')
    ordering = ('-created',)
    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('name', 'slug', 'category', 'description', 'image')
        }),
        ('Giá & Kho', {
            'fields': ('price', 'discount_price', 'stock', 'available')
        }),
        ('Hiển thị đặc biệt', {
            'fields': ('featured', 'badge'),
            'description': 'Cài đặt hiển thị đặc biệt cho sản phẩm nổi bật'
        }),
    )

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'image_tag')

    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="80" height="80" style="object-fit: cover;" />', obj.image.url)
        return "-"
    image_tag.short_description = 'Image'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at', 'status')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username',)

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'quantity', 'price')
    list_filter = ('order', 'product')

from django.contrib import admin
from .models import Cart, CartItem

# Hiển thị CartItem trong trang Cart
class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0  # Không hiện thêm dòng trống

# Hiển thị Cart và kèm theo các CartItem liên quan
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at')  # Hiển thị cột trong danh sách
    inlines = [CartItemInline]  # Cho phép xem và sửa CartItem trong Cart

# Nếu muốn có riêng CartItem trong admin
@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created', 'active')
    list_filter = ('rating', 'active', 'created')
    search_fields = ('user__username', 'product__name', 'comment')
    list_editable = ('active',)
    actions = ['approve_reviews']
    
    def approve_reviews(self, request, queryset):
        queryset.update(active=True)
    approve_reviews.short_description = 'Duyệt các đánh giá đã chọn'

