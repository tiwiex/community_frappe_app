// Community App Main JavaScript

$(document).ready(function() {
    // Initialize animations
    initAnimations();
    
    // Initialize countdown timer
    initCountdown();
    
    // Initialize smooth scrolling
    initSmoothScrolling();
    
    // Initialize mobile menu
    initMobileMenu();
});

// Animation initialization
function initAnimations() {
    // Animate elements on scroll
    $(window).scroll(function() {
        $('.ftco-animate').each(function() {
            var elementTop = $(this).offset().top;
            var elementBottom = elementTop + $(this).outerHeight();
            var viewportTop = $(window).scrollTop();
            var viewportBottom = viewportTop + $(window).height();
            
            if (elementBottom > viewportTop && elementTop < viewportBottom) {
                $(this).addClass('animate');
            }
        });
    });
    
    // Trigger initial animation check
    $(window).trigger('scroll');
}

// Countdown timer functionality
function initCountdown() {
    function updateCountdown() {
        // Set the target date (December 31st of current year)
        const now = new Date();
        const currentYear = now.getFullYear();
        const targetDate = new Date(currentYear, 11, 31, 23, 59, 59); // December 31st
        
        // If we've passed this year's date, set for next year
        if (now > targetDate) {
            targetDate.setFullYear(currentYear + 1);
        }
        
        const timeLeft = targetDate - now;
        
        if (timeLeft > 0) {
            const days = Math.floor(timeLeft / (1000 * 60 * 60 * 24));
            const hours = Math.floor((timeLeft % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
            const minutes = Math.floor((timeLeft % (1000 * 60 * 60)) / (1000 * 60));
            const seconds = Math.floor((timeLeft % (1000 * 60)) / 1000);
            
            $('#days').text(days.toString().padStart(2, '0'));
            $('#hours').text(hours.toString().padStart(2, '0'));
            $('#minutes').text(minutes.toString().padStart(2, '0'));
            $('#seconds').text(seconds.toString().padStart(2, '0'));
        } else {
            // Countdown finished
            $('#days').text('00');
            $('#hours').text('00');
            $('#minutes').text('00');
            $('#seconds').text('00');
        }
    }
    
    // Update countdown every second
    setInterval(updateCountdown, 1000);
    updateCountdown(); // Initial call
}

// Smooth scrolling for anchor links
function initSmoothScrolling() {
    $('a[href*="#"]:not([href="#"])').click(function() {
        if (location.pathname.replace(/^\//, '') == this.pathname.replace(/^\//, '') && location.hostname == this.hostname) {
            var target = $(this.hash);
            target = target.length ? target : $('[name=' + this.hash.slice(1) + ']');
            if (target.length) {
                $('html, body').animate({
                    scrollTop: target.offset().top - 100
                }, 1000);
                return false;
            }
        }
    });
}

// Mobile menu functionality
function initMobileMenu() {
    $('.navbar-toggler').click(function() {
        $('.navbar-collapse').toggleClass('show');
    });
    
    // Close mobile menu when clicking on a link
    $('.navbar-nav .nav-link').click(function() {
        $('.navbar-collapse').removeClass('show');
    });
}

// Counter animation
function animateCounters() {
    $('.number').each(function() {
        var $this = $(this);
        var countTo = $this.attr('data-number');
        
        $({ countNum: $this.text() }).animate({
            countNum: countTo
        }, {
            duration: 2000,
            easing: 'linear',
            step: function() {
                $this.text(Math.floor(this.countNum));
            },
            complete: function() {
                $this.text(this.countNum);
            }
        });
    });
}

// Initialize counter animation when elements come into view
$(window).scroll(function() {
    $('.number').each(function() {
        var elementTop = $(this).offset().top;
        var elementBottom = elementTop + $(this).outerHeight();
        var viewportTop = $(window).scrollTop();
        var viewportBottom = viewportTop + $(window).height();
        
        if (elementBottom > viewportTop && elementTop < viewportBottom && !$(this).hasClass('animated')) {
            $(this).addClass('animated');
            animateCounters();
        }
    });
});

// Meeting filter functionality
$(document).ready(function() {
    $('.btn-group button').on('click', function() {
        $('.btn-group button').removeClass('active');
        $(this).addClass('active');
        
        var filter = $(this).data('filter');
        
        $('.meeting-item').hide();
        if (filter === 'all') {
            $('.meeting-item').show();
        } else {
            $('.meeting-item.' + filter).show();
        }
    });
});

// Utility functions
function showNotification(message, type = 'info') {
    // Create notification element
    var notification = $('<div class="notification notification-' + type + '">' + message + '</div>');
    
    // Add styles
    notification.css({
        position: 'fixed',
        top: '20px',
        right: '20px',
        padding: '15px 20px',
        borderRadius: '5px',
        color: '#fff',
        zIndex: '9999',
        maxWidth: '300px'
    });
    
    // Set background color based on type
    switch(type) {
        case 'success':
            notification.css('background-color', '#27ae60');
            break;
        case 'error':
            notification.css('background-color', '#e74c3c');
            break;
        case 'warning':
            notification.css('background-color', '#f39c12');
            break;
        default:
            notification.css('background-color', '#3498db');
    }
    
    // Add to page
    $('body').append(notification);
    
    // Remove after 3 seconds
    setTimeout(function() {
        notification.fadeOut(function() {
            notification.remove();
        });
    }, 3000);
}

// Form validation
function validateForm(formId) {
    var isValid = true;
    var form = $('#' + formId);
    
    form.find('input[required], textarea[required], select[required]').each(function() {
        if ($(this).val() === '') {
            $(this).addClass('error');
            isValid = false;
        } else {
            $(this).removeClass('error');
        }
    });
    
    return isValid;
}

// Add error styles
$('<style>')
    .prop('type', 'text/css')
    .html(`
        .error {
            border-color: #e74c3c !important;
            box-shadow: 0 0 5px rgba(231, 76, 60, 0.3) !important;
        }
    `)
    .appendTo('head');
