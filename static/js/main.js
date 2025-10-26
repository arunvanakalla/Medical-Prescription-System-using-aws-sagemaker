// Medical Prescription AI - Main JavaScript

$(document).ready(function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Add smooth scrolling
    $('a[href*="#"]').on('click', function(e) {
        e.preventDefault();
        var target = $(this.hash);
        if (target.length) {
            $('html, body').animate({
                scrollTop: target.offset().top - 80
            }, 800);
        }
    });

    // Add loading states to forms
    $('form').on('submit', function() {
        var submitBtn = $(this).find('button[type="submit"]');
        var originalText = submitBtn.html();
        
        submitBtn.prop('disabled', true);
        submitBtn.html('<i class="fas fa-spinner fa-spin me-2"></i>Processing...');
        
        // Re-enable after 5 seconds as fallback
        setTimeout(function() {
            submitBtn.prop('disabled', false);
            submitBtn.html(originalText);
        }, 5000);
    });

    // Add fade-in animation to cards
    $('.card').addClass('fade-in-up');
});

// Utility functions
function showAlert(message, type = 'info', duration = 5000) {
    var alertClass = 'alert-' + type;
    var alertHtml = `
        <div class="alert ${alertClass} alert-dismissible fade show" role="alert">
            <i class="fas fa-${getAlertIcon(type)} me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    // Remove existing alerts
    $('.alert').remove();
    
    // Add new alert
    $('main').prepend(alertHtml);
    
    // Auto-dismiss after duration
    if (duration > 0) {
        setTimeout(function() {
            $('.alert').fadeOut();
        }, duration);
    }
}

function getAlertIcon(type) {
    var icons = {
        'success': 'check-circle',
        'danger': 'exclamation-triangle',
        'warning': 'exclamation-triangle',
        'info': 'info-circle'
    };
    return icons[type] || 'info-circle';
}

function formatScore(score) {
    var percentage = Math.round(score * 20);
    var className = 'score-high';
    
    if (score < 3) {
        className = 'score-low';
    } else if (score < 4) {
        className = 'score-medium';
    }
    
    return `<span class="${className}">${score} (${percentage}%)</span>`;
}

function formatPrescription(prescription) {
    if (!prescription || prescription === 'No prescription details available') {
        return '<em class="text-muted">No prescription details available</em>';
    }
    
    // Split by common separators and format
    var parts = prescription.split(/[,;]/);
    var formatted = parts.map(function(part) {
        return part.trim();
    }).filter(function(part) {
        return part.length > 0;
    });
    
    if (formatted.length === 0) {
        return prescription;
    }
    
    return formatted.map(function(part) {
        return `<li class="mb-1">${part}</li>`;
    }).join('');
}

// API helper functions
function apiCall(url, method = 'GET', data = null) {
    var options = {
        url: url,
        method: method,
        contentType: 'application/json'
    };
    
    if (data) {
        options.data = JSON.stringify(data);
    }
    
    return $.ajax(options);
}

// Error handling
$(document).ajaxError(function(event, xhr, settings, thrownError) {
    console.error('AJAX Error:', {
        url: settings.url,
        status: xhr.status,
        error: thrownError,
        response: xhr.responseText
    });
    
    var errorMessage = 'An error occurred while processing your request.';
    
    if (xhr.responseJSON && xhr.responseJSON.error) {
        errorMessage = xhr.responseJSON.error;
    } else if (xhr.status === 0) {
        errorMessage = 'Unable to connect to the server. Please check your connection.';
    } else if (xhr.status === 500) {
        errorMessage = 'Server error. Please try again later.';
    }
    
    showAlert(errorMessage, 'danger');
});

// Loading states
function showLoading(element, text = 'Loading...') {
    var $element = $(element);
    $element.addClass('loading');
    $element.prop('disabled', true);
    
    if ($element.is('button')) {
        var originalText = $element.html();
        $element.data('original-text', originalText);
        $element.html('<i class="fas fa-spinner fa-spin me-2"></i>' + text);
    }
}

function hideLoading(element) {
    var $element = $(element);
    $element.removeClass('loading');
    $element.prop('disabled', false);
    
    if ($element.is('button') && $element.data('original-text')) {
        $element.html($element.data('original-text'));
    }
}

// Form validation
function validateForm(formId) {
    var $form = $('#' + formId);
    var isValid = true;
    
    $form.find('[required]').each(function() {
        var $field = $(this);
        var value = $field.val();
        
        if (!value || value.trim() === '') {
            $field.addClass('is-invalid');
            isValid = false;
        } else {
            $field.removeClass('is-invalid');
        }
    });
    
    return isValid;
}

// Clear form validation
function clearFormValidation(formId) {
    $('#' + formId + ' .is-invalid').removeClass('is-invalid');
}

// Export functions for global use
window.MedicalPrescriptionAI = {
    showAlert: showAlert,
    formatScore: formatScore,
    formatPrescription: formatPrescription,
    apiCall: apiCall,
    showLoading: showLoading,
    hideLoading: hideLoading,
    validateForm: validateForm,
    clearFormValidation: clearFormValidation
};




