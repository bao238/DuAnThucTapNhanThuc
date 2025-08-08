document.addEventListener('DOMContentLoaded', function() {
    // ===== ENHANCED PRODUCT GALLERY =====
    const mainImage = document.getElementById('mainImage');
    const galleryThumbs = document.querySelectorAll('.gallery-thumb');
    const zoomContainer = document.getElementById('zoomContainer');
    const galleryNavPrev = document.querySelector('.gallery-nav.prev');
    const galleryNavNext = document.querySelector('.gallery-nav.next');

    // Initialize current image index
    let currentImageIndex = 0;

    // ===== SIMILAR PRODUCTS ANIMATION =====
    initSimilarProductsAnimation();

    // Enhanced Gallery Functionality
    if (galleryThumbs.length > 0) {
        // Store all image sources
        const imageSources = Array.from(galleryThumbs).map(thumb => thumb.getAttribute('data-src'));

        // Click handler for thumbnails with smooth transition
        galleryThumbs.forEach((thumb, index) => {
            thumb.addEventListener('click', function() {
                // Save current index
                currentImageIndex = index;

                // Update main image with fade effect
                if (mainImage) {
                    mainImage.style.opacity = '0';
                    setTimeout(() => {
                        const imgSrc = this.getAttribute('data-src');
                        mainImage.src = imgSrc;
                        mainImage.style.opacity = '1';
                    }, 200);
                }

                // Update active thumb with animated effect
                galleryThumbs.forEach(t => {
                    t.classList.remove('active');
                    t.style.transform = '';
                });
                this.classList.add('active');
                this.style.transform = 'translateY(-5px)';
            });
        });

        // Gallery Navigation (Previous/Next)
        if (galleryNavPrev && galleryNavNext) {
            galleryNavPrev.addEventListener('click', function() {
                navigateGallery('prev');
            });

            galleryNavNext.addEventListener('click', function() {
                navigateGallery('next');
            });

            // Keyboard navigation
            document.addEventListener('keydown', function(e) {
                if (e.key === 'ArrowLeft') {
                    navigateGallery('prev');
                } else if (e.key === 'ArrowRight') {
                    navigateGallery('next');
                }
            });
        }

        // Gallery Navigation Function
        function navigateGallery(direction) {
            if (direction === 'prev') {
                currentImageIndex = (currentImageIndex - 1 + imageSources.length) % imageSources.length;
            } else {
                currentImageIndex = (currentImageIndex + 1) % imageSources.length;
            }

            // Update main image with transition
            if (mainImage) {
                mainImage.style.opacity = '0';
                setTimeout(() => {
                    mainImage.src = imageSources[currentImageIndex];
                    mainImage.style.opacity = '1';
                }, 200);
            }

            // Update active thumb
            galleryThumbs.forEach((t, i) => {
                t.classList.remove('active');
                t.style.transform = '';
                if (i === currentImageIndex) {
                    t.classList.add('active');
                    t.style.transform = 'translateY(-5px)';
                    // Scroll thumb into view if needed
                    t.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'center' });
                }
            });
        }

        // Swipe support for mobile
        if (mainImage) {
            let touchStartX = 0;
            let touchEndX = 0;

            mainImage.addEventListener('touchstart', function(e) {
                touchStartX = e.changedTouches[0].screenX;
            });

            mainImage.addEventListener('touchend', function(e) {
                touchEndX = e.changedTouches[0].screenX;
                handleSwipe();
            });

            function handleSwipe() {
                const swipeThreshold = 50;
                if (touchEndX < touchStartX - swipeThreshold) {
                    // Swipe left - show next image
                    navigateGallery('next');
                } else if (touchEndX > touchStartX + swipeThreshold) {
                    // Swipe right - show previous image
                    navigateGallery('prev');
                }
            }
        }
    }

    // ===== ENHANCED IMAGE ZOOM =====
    if (zoomContainer && mainImage) {
        // Advanced Image Zoom
        let isZoomed = false;

        // Zoom on hover for desktop
        zoomContainer.addEventListener('mousemove', function(e) {
            if (window.innerWidth < 768) return; // Disable on mobile

            const { left, top, width, height } = zoomContainer.getBoundingClientRect();
            const x = (e.clientX - left) / width;
            const y = (e.clientY - top) / height;

            // Calculate transform position
            const transformX = Math.max(0, Math.min(100, x * 100));
            const transformY = Math.max(0, Math.min(100, y * 100));

            // Apply transform with smooth transition
            mainImage.style.transformOrigin = `${transformX}% ${transformY}%`;

            if (!isZoomed) {
                mainImage.style.transform = 'scale(1.75)';
                isZoomed = true;
            }
        });

        // Reset zoom on mouse leave
        zoomContainer.addEventListener('mouseleave', function() {
            if (isZoomed) {
                mainImage.style.transform = 'scale(1)';
                isZoomed = false;
            }
        });

        // Double tap zoom for mobile
        let lastTap = 0;
        zoomContainer.addEventListener('touchend', function(e) {
            const currentTime = new Date().getTime();
            const tapLength = currentTime - lastTap;

            if (tapLength < 300 && tapLength > 0) {
                // Double tap detected
                e.preventDefault();
                if (!isZoomed) {
                    // Get tap position for zoom focus
                    const touch = e.changedTouches[0];
                    const { left, top, width, height } = zoomContainer.getBoundingClientRect();
                    const x = (touch.clientX - left) / width * 100;
                    const y = (touch.clientY - top) / height * 100;

                    mainImage.style.transformOrigin = `${x}% ${y}%`;
                    mainImage.style.transform = 'scale(2)';
                    isZoomed = true;
                } else {
                    mainImage.style.transform = 'scale(1)';
                    isZoomed = false;
                }
            }
            lastTap = currentTime;
        });
    }

    // ===== ENHANCED QUANTITY SELECTOR =====
    const quantityInput = document.getElementById('productQuantity');
    const decreaseBtn = document.getElementById('decreaseQuantity');
    const increaseBtn = document.getElementById('increaseQuantity');

    if (quantityInput && decreaseBtn && increaseBtn) {
        // Animated quantity buttons
        decreaseBtn.addEventListener('click', function() {
            const currentValue = parseInt(quantityInput.value);
            if (currentValue > 1) {
                // Add animation class
                this.classList.add('quantity-btn-active');
                setTimeout(() => this.classList.remove('quantity-btn-active'), 200);

                // Update value with animation
                quantityInput.classList.add('quantity-changed');
                setTimeout(() => {
                    quantityInput.value = currentValue - 1;
                    quantityInput.classList.remove('quantity-changed');
                }, 150);
            }
        });

        increaseBtn.addEventListener('click', function() {
            const currentValue = parseInt(quantityInput.value);
            const maxValue = parseInt(quantityInput.getAttribute('max'));
            if (currentValue < maxValue) {
                // Add animation class
                this.classList.add('quantity-btn-active');
                setTimeout(() => this.classList.remove('quantity-btn-active'), 200);

                // Update value with animation
                quantityInput.classList.add('quantity-changed');
                setTimeout(() => {
                    quantityInput.value = currentValue + 1;
                    quantityInput.classList.remove('quantity-changed');
                }, 150);
            }
        });

        // Ensure quantity is within valid range with visual feedback
        quantityInput.addEventListener('change', function() {
            const currentValue = parseInt(this.value);
            const maxValue = parseInt(this.getAttribute('max'));

            if (isNaN(currentValue) || currentValue < 1) {
                this.classList.add('quantity-invalid');
                setTimeout(() => {
                    this.value = 1;
                    this.classList.remove('quantity-invalid');
                }, 300);
            } else if (currentValue > maxValue) {
                this.classList.add('quantity-invalid');
                setTimeout(() => {
                    this.value = maxValue;
                    this.classList.remove('quantity-invalid');
                }, 300);
            }
        });
    }

    // ===== ENHANCED ADD TO CART =====
    const addToCartBtn = document.querySelector('.add-to-cart-btn');

    if (addToCartBtn && quantityInput) {
        addToCartBtn.addEventListener('click', function(e) {
            e.preventDefault();

            // Add animation to button
            this.classList.add('btn-adding');

            const productId = this.getAttribute('data-product-id');
            const quantity = quantityInput.value;

            // Show visual feedback
            const productTitle = document.querySelector('.product-title').textContent;
            showAddToCartNotification(productTitle, quantity);

            // Modify the cart URL to include quantity
            let cartUrl = this.getAttribute('href');
            if (cartUrl.indexOf('?') === -1) {
                cartUrl += `?quantity=${quantity}`;
            } else {
                cartUrl += `&quantity=${quantity}`;
            }

            // Navigate to the cart URL after animation completes
            setTimeout(() => {
                window.location.href = cartUrl;
            }, 600);
        });

        // Add to cart notification function
        function showAddToCartNotification(productName, quantity) {
            // Create notification element
            const notification = document.createElement('div');
            notification.className = 'add-to-cart-notification';
            notification.innerHTML = `
                <div class="notification-icon"><i class="bi bi-check-circle-fill"></i></div>
                <div class="notification-content">
                    <div class="notification-title">Đã thêm vào giỏ hàng!</div>
                    <div class="notification-details">${quantity} x ${productName}</div>
                </div>
            `;

            // Add to DOM
            document.body.appendChild(notification);

            // Trigger animation
            setTimeout(() => notification.classList.add('show'), 10);

            // Remove after animation
            setTimeout(() => {
                notification.classList.remove('show');
                setTimeout(() => notification.remove(), 300);
            }, 2500);
        }
    }

    // ===== ENHANCED PRODUCT TABS =====
    // Phần này được chuyển sang xử lý trực tiếp trong file HTML
    // để tránh xung đột giữa hai đoạn mã

    // ===== COUNTDOWN TIMER =====
    const countdownElement = document.getElementById('promotionCountdown');

    if (countdownElement) {
        // Set end date (example: 3 days from now)
        const endDate = new Date();
        endDate.setDate(endDate.getDate() + 3);

        // Update countdown every second
        const countdownInterval = setInterval(updateCountdown, 1000);

        function updateCountdown() {
            const now = new Date();
            const distance = endDate - now;

            // Time calculations
            const days = Math.floor(distance / (1000 * 60 * 60 * 24));
            const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
            const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
            const seconds = Math.floor((distance % (1000 * 60)) / 1000);

            // Update countdown values with animation
            updateCountdownValue('countdown-days', days);
            updateCountdownValue('countdown-hours', hours);
            updateCountdownValue('countdown-minutes', minutes);
            updateCountdownValue('countdown-seconds', seconds);

            // If countdown is finished
            if (distance < 0) {
                clearInterval(countdownInterval);
                countdownElement.innerHTML = '<div class="expired-message">Khuyến mãi đã kết thúc!</div>';
            }
        }

        // Update countdown value with flip animation
        function updateCountdownValue(elementId, value) {
            const element = document.getElementById(elementId);
            if (!element) return;

            const currentValue = element.textContent;
            const newValue = value.toString().padStart(2, '0');

            if (currentValue !== newValue) {
                element.classList.add('flip');
                setTimeout(() => {
                    element.textContent = newValue;
                    element.classList.remove('flip');
                }, 250);
            }
        }

        // Initial update
        updateCountdown();
    }

    // ===== RATING STARS =====
    const ratingStars = document.querySelectorAll('.rating-stars .bi-star, .rating-stars .bi-star-fill');
    const ratingInput = document.querySelector('input[name="rating"]');

    if (ratingStars.length > 0 && ratingInput) {
        // Set initial rating if exists
        const initialRating = parseInt(ratingInput.value) || 0;
        updateStars(initialRating);

        ratingStars.forEach(star => {
            // Enhanced hover effect
            star.addEventListener('mouseenter', function() {
                const rating = parseInt(this.getAttribute('data-rating'));
                hoverStars(rating);
            });

            // Enhanced click to set rating with animation
            star.addEventListener('click', function() {
                const rating = parseInt(this.getAttribute('data-rating'));

                // Add pulse animation
                this.classList.add('star-selected');
                setTimeout(() => this.classList.remove('star-selected'), 300);

                updateStars(rating);
                ratingInput.value = rating;
            });
        });

        // Reset stars on mouse leave
        document.querySelector('.rating-stars').addEventListener('mouseleave', function() {
            const currentRating = parseInt(ratingInput.value) || 0;
            updateStars(currentRating);
        });

        function hoverStars(rating) {
            ratingStars.forEach((star, index) => {
                if (index < rating) {
                    star.classList.remove('bi-star');
                    star.classList.add('bi-star-fill');
                    star.style.transform = 'scale(1.2)';
                    star.style.color = '#fcc419';
                } else {
                    star.classList.remove('bi-star-fill');
                    star.classList.add('bi-star');
                    star.style.transform = 'scale(1)';
                    star.style.color = '';
                }
            });
        }

        function updateStars(rating) {
            ratingStars.forEach((star, index) => {
                star.style.transition = 'all 0.2s ease';
                if (index < rating) {
                    star.classList.remove('bi-star');
                    star.classList.add('bi-star-fill');
                    star.style.transform = 'scale(1)';
                    star.style.color = '#fcc419';
                } else {
                    star.classList.remove('bi-star-fill');
                    star.classList.add('bi-star');
                    star.style.transform = 'scale(1)';
                    star.style.color = '';
                }
            });
        }
    }

    // ===== STICKY PRODUCT INFO =====
    const productInfo = document.querySelector('.product-info');
    const productGallery = document.querySelector('.product-gallery');

    if (productInfo && productGallery && window.innerWidth >= 992) {
        const productInfoHeight = productInfo.offsetHeight;
        const productGalleryHeight = productGallery.offsetHeight;

        // Only enable sticky behavior if product info is taller than gallery
        if (productInfoHeight > productGalleryHeight) {
            window.addEventListener('scroll', function() {
                const scrollPosition = window.scrollY;
                const galleryTop = productGallery.getBoundingClientRect().top + window.scrollY;
                const galleryBottom = galleryTop + productGalleryHeight;

                if (scrollPosition > galleryTop) {
                    const maxScroll = galleryBottom - productInfoHeight;

                    if (scrollPosition < maxScroll) {
                        productInfo.style.transform = `translateY(${scrollPosition - galleryTop}px)`;
                    } else {
                        productInfo.style.transform = `translateY(${maxScroll - galleryTop}px)`;
                    }
                } else {
                    productInfo.style.transform = 'translateY(0)';
                }
            });
        }
    }

    // ===== RECENTLY VIEWED PRODUCTS =====
    // Save current product to recently viewed
    const productId = document.querySelector('.add-to-cart-btn')?.getAttribute('data-product-id');
    const productName = document.querySelector('.product-title')?.textContent;
    const productImage = document.getElementById('mainImage')?.src;
    const productPrice = document.querySelector('.current-price')?.textContent;

    if (productId && productName && productImage) {
        // Get existing recently viewed products
        let recentlyViewed = JSON.parse(localStorage.getItem('recentlyViewed') || '[]');

        // Add current product to the beginning
        const currentProduct = {
            id: productId,
            name: productName,
            image: productImage,
            price: productPrice,
            url: window.location.href
        };

        // Remove if already exists
        recentlyViewed = recentlyViewed.filter(product => product.id !== productId);

        // Add to beginning
        recentlyViewed.unshift(currentProduct);

        // Limit to 5 products
        recentlyViewed = recentlyViewed.slice(0, 5);

        // Save back to localStorage
        localStorage.setItem('recentlyViewed', JSON.stringify(recentlyViewed));
    }

    // ===== ADD CSS FOR NEW FEATURES =====
    const styleElement = document.createElement('style');
    styleElement.textContent = `
        /* Gallery and Image Zoom */
        .gallery-main img {
            transition: opacity 0.3s ease, transform 0.5s ease;
        }

        .gallery-thumb {
            transition: all 0.3s ease;
        }

        .gallery-thumb.active {
            border-color: var(--primary-color);
            transform: translateY(-5px);
            box-shadow: 0 5px 15px rgba(var(--primary-color-rgb), 0.3);
        }

        .gallery-nav {
            opacity: 0.7;
            transition: all 0.3s ease;
        }

        .gallery-nav:hover {
            opacity: 1;
            transform: translateY(-50%) scale(1.1);
        }

        /* Quantity Controls */
        .quantity-btn-active {
            background-color: var(--light-bg) !important;
            transform: scale(0.95);
        }

        .quantity-changed {
            background-color: rgba(var(--primary-color-rgb), 0.1);
            transform: scale(1.05);
        }

        .quantity-invalid {
            background-color: rgba(var(--danger-color-rgb), 0.1);
            color: var(--danger-color);
            animation: shake 0.5s ease-in-out;
        }

        @keyframes shake {
            0%, 100% { transform: translateX(0); }
            20%, 60% { transform: translateX(-5px); }
            40%, 80% { transform: translateX(5px); }
        }

        /* Add to Cart Animation */
        .btn-adding {
            position: relative;
            overflow: hidden;
        }

        .btn-adding::after {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
            animation: shine 1s ease-in-out;
        }

        @keyframes shine {
            to { left: 100%; }
        }

        /* Add to Cart Notification */
        .add-to-cart-notification {
            position: fixed;
            top: 20px;
            right: 20px;
            display: flex;
            align-items: center;
            background: white;
            border-left: 4px solid var(--success-color);
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            z-index: 1000;
            transform: translateX(120%);
            opacity: 0;
            transition: all 0.3s ease;
        }

        .add-to-cart-notification.show {
            transform: translateX(0);
            opacity: 1;
        }

        .notification-icon {
            color: var(--success-color);
            font-size: 24px;
            margin-right: 15px;
        }

        .notification-title {
            font-weight: 600;
            margin-bottom: 5px;
        }

        .notification-details {
            font-size: 14px;
            color: var(--text-muted);
        }

        /* Tab Transitions */
        .tab-pane {
            transition: opacity 0.3s ease;
        }

        /* Countdown Animation */
        .countdown-value {
            transition: all 0.3s ease;
        }

        .countdown-value.flip {
            transform: rotateX(90deg);
        }

        /* Rating Stars Animation */
        .rating-stars i {
            transition: all 0.2s ease;
        }

        .star-selected {
            animation: pulse 0.3s ease-in-out;
        }

        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.5); }
            100% { transform: scale(1); }
        }

        /* Similar Products Animation */
        .product-card-sm {
            transition: all 0.3s ease;
        }

        .product-card-sm:hover {
            transform: translateY(-10px);
            box-shadow: 0 15px 30px rgba(0, 0, 0, 0.15);
        }

        .product-card-sm .product-card-image {
            height: 200px;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
            overflow: hidden;
            background-color: #fff;
            border-radius: 8px;
            margin-bottom: 15px;
        }

        .product-card-sm .product-card-image img {
            transition: all 0.5s ease;
            max-width: 90%;
            max-height: 160px;
            object-fit: contain;
        }

        .product-card-sm:hover .product-card-image img {
            transform: scale(1.1);
        }

        .product-badge {
            position: absolute;
            top: 10px;
            left: 10px;
            z-index: 10;
            padding: 5px 10px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: bold;
            color: white;
        }

        .similar-products .section-title {
            position: relative;
            overflow: hidden;
        }

        .similar-products .section-title::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 15px;
            width: 50px;
            height: 3px;
            background-color: var(--accent-color);
            transition: width 0.3s ease;
        }

        .similar-products:hover .section-title::after {
            width: 100px;
        }

        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .similar-products .col {
            opacity: 0;
            animation: fadeInUp 0.5s ease forwards;
        }

        .similar-products .col:nth-child(1) { animation-delay: 0.1s; }
        .similar-products .col:nth-child(2) { animation-delay: 0.2s; }
        .similar-products .col:nth-child(3) { animation-delay: 0.3s; }
        .similar-products .col:nth-child(4) { animation-delay: 0.4s; }
        .similar-products .col:nth-child(5) { animation-delay: 0.5s; }
        .similar-products .col:nth-child(6) { animation-delay: 0.6s; }
        .similar-products .col:nth-child(7) { animation-delay: 0.7s; }
        .similar-products .col:nth-child(8) { animation-delay: 0.8s; }
    `;
    document.head.appendChild(styleElement);
});

// Function to initialize similar products animation and interaction
function initSimilarProductsAnimation() {
    // Get all similar product cards
    const similarProductCards = document.querySelectorAll('.similar-products .product-card-sm');

    // Add intersection observer to animate products when they come into view
    if (similarProductCards.length > 0) {
        const options = {
            root: null,
            rootMargin: '0px',
            threshold: 0.1
        };

        const observer = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    // Add animation class to the parent column
                    const col = entry.target.closest('.col');
                    if (col) {
                        col.style.opacity = '1';
                    }
                    // Stop observing once animated
                    observer.unobserve(entry.target);
                }
            });
        }, options);

        // Observe each product card
        similarProductCards.forEach(card => {
            observer.observe(card);
        });
    }
}
