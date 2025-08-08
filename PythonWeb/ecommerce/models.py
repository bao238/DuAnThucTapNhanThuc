from django.db import models
from django.contrib.auth.models import User

# Customer - kế thừa từ User thông qua liên kết 1-1
class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255)
    address = models.TextField()
    phone_number = models.CharField(max_length=20)

    def __str__(self):
        return self.full_name


# Model Danh mục sản phẩm
class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='categories/', blank=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

# Model Sản phẩm
class Product(models.Model):
    BADGE_CHOICES = (
        ('new', 'New'),
        ('hot', 'Hot'),
        ('sale', 'Sale'),
        ('none', 'None'),
    )
    
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    stock = models.PositiveIntegerField()
    available = models.BooleanField(default=True)
    featured = models.BooleanField(default=False, help_text='Đánh dấu sản phẩm này là sản phẩm nổi bật')
    badge = models.CharField(max_length=10, choices=BADGE_CHOICES, default='none', help_text='Nhãn hiển thị trên sản phẩm')
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    image = models.ImageField(upload_to='products/')
    promotion_end = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ('-created',)
        
    def __str__(self):
        return self.name

    @property
    def sale_price(self):
        return self.discount_price if self.discount_price else self.price

    @property
    def formatted_price(self):
        return self._format_currency(self.price)
    
    @property
    def formatted_sale_price(self):
        return self._format_currency(self.sale_price)
    
    @property
    def discount_percentage(self):
        if self.discount_price and self.price and self.price > 0:
            percent = 100 - (self.discount_price / self.price * 100)
            return int(percent)
        return None
    
    def _format_currency(self, value):
        try:
            return f"{value:,.0f} VND".replace(",", ".")
        except (TypeError, ValueError):
            return "0 VND"


# Model Hình ảnh sản phẩm (nhiều hình cho 1 sản phẩm)
class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='product_images/')
    alt_text = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"Image for {self.product.name}"

# Model Đánh giá sản phẩm
class Review(models.Model):
    product = models.ForeignKey(Product, related_name='reviews', on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ('-created',)
        unique_together = ('user', 'product')
        verbose_name = 'Đánh giá'
        verbose_name_plural = 'Đánh giá'

    def __str__(self):
        return f"Review by {self.user.username} for {self.product.name}"

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey('Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=0)


# Model Đơn hàng
class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, null=True, related_name='orders')
    order_number = models.CharField(max_length=20, unique=True)
    shipping_address = models.TextField()
    billing_address = models.TextField()
    phone = models.CharField(max_length=15)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.order_number

# Model Chi tiết đơn hàng
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product.name} in order {self.order.order_number}"
