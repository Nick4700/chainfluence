// Custom Popup System
(function() {
    'use strict';

    // Open popup
    function openPopup(popupId) {
        const popup = document.getElementById(popupId);
        if (popup) {
            popup.classList.add('active');
            document.body.style.overflow = 'hidden';
        }
    }

    // Close popup
    function closePopup(popupId) {
        const popup = document.getElementById(popupId);
        if (popup) {
            popup.classList.remove('active');
            document.body.style.overflow = '';
        }
    }

    // Initialize popups when DOM is ready
    document.addEventListener('DOMContentLoaded', function() {
        // Handle popup open buttons
        document.querySelectorAll('[data-popup-open]').forEach(function(button) {
            button.addEventListener('click', function(e) {
                e.preventDefault();
                const popupId = this.getAttribute('data-popup-open');
                openPopup(popupId);
            });
        });

        // Handle popup close buttons
        document.querySelectorAll('[data-popup-close]').forEach(function(button) {
            button.addEventListener('click', function(e) {
                e.preventDefault();
                const popupId = this.getAttribute('data-popup-close');
                closePopup(popupId);
            });
        });

        // Close popup when clicking overlay
        document.querySelectorAll('.custom-popup-overlay').forEach(function(overlay) {
            overlay.addEventListener('click', function() {
                const popup = this.closest('.custom-popup');
                if (popup) {
                    closePopup(popup.id);
                }
            });
        });

        // Close popup with Escape key
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                const activePopup = document.querySelector('.custom-popup.active');
                if (activePopup) {
                    closePopup(activePopup.id);
                }
            }
        });
    });

    // Export functions globally
    window.openPopup = openPopup;
    window.closePopup = closePopup;
})();

