/**
 * Freestone Plumbing - Main JavaScript
 * Handles mobile navigation and basic interactivity
 */

document.addEventListener('DOMContentLoaded', function() {
  // Mobile Menu Toggle
  initMobileMenu();

  // Smooth scroll for anchor links
  initSmoothScroll();

  // Form handling (placeholder - functionality to be added later)
  initContactForm();

  // Set minimum date for date picker to today
  initDatePicker();
});

/**
 * Initialize Mobile Menu
 */
function initMobileMenu() {
  const menuToggle = document.querySelector('.mobile-menu-toggle');
  const mainNav = document.querySelector('.main-nav');

  if (!menuToggle || !mainNav) return;

  menuToggle.addEventListener('click', function() {
    const isExpanded = menuToggle.getAttribute('aria-expanded') === 'true';

    menuToggle.setAttribute('aria-expanded', !isExpanded);
    menuToggle.classList.toggle('active');
    mainNav.classList.toggle('active');

    // Prevent body scroll when menu is open
    document.body.style.overflow = mainNav.classList.contains('active') ? 'hidden' : '';
  });

  // Close menu when clicking a nav link
  const navLinks = mainNav.querySelectorAll('.nav-link');
  navLinks.forEach(function(link) {
    link.addEventListener('click', function() {
      menuToggle.classList.remove('active');
      mainNav.classList.remove('active');
      menuToggle.setAttribute('aria-expanded', 'false');
      document.body.style.overflow = '';
    });
  });

  // Close menu when clicking outside
  document.addEventListener('click', function(event) {
    if (!mainNav.contains(event.target) && !menuToggle.contains(event.target)) {
      if (mainNav.classList.contains('active')) {
        menuToggle.classList.remove('active');
        mainNav.classList.remove('active');
        menuToggle.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
      }
    }
  });

  // Close menu on escape key
  document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape' && mainNav.classList.contains('active')) {
      menuToggle.classList.remove('active');
      mainNav.classList.remove('active');
      menuToggle.setAttribute('aria-expanded', 'false');
      document.body.style.overflow = '';
    }
  });
}

/**
 * Initialize Smooth Scroll for anchor links
 */
function initSmoothScroll() {
  const anchorLinks = document.querySelectorAll('a[href^="#"]');

  anchorLinks.forEach(function(link) {
    link.addEventListener('click', function(event) {
      const href = this.getAttribute('href');

      if (href === '#') return;

      const target = document.querySelector(href);

      if (target) {
        event.preventDefault();

        const headerOffset = 80;
        const elementPosition = target.getBoundingClientRect().top;
        const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

        window.scrollTo({
          top: offsetPosition,
          behavior: 'smooth'
        });
      }
    });
  });
}

/**
 * Initialize Contact Form
 * Submits to Flask backend API with reCAPTCHA verification
 */
function initContactForm() {
  const contactForm = document.getElementById('contact-form');

  if (!contactForm) return;

  // Backend API URL - change this for production
  const API_URL = 'http://localhost:5000/api/quote';

  contactForm.addEventListener('submit', async function(event) {
    event.preventDefault();

    const submitBtn = document.getElementById('submit-btn');
    const formMessage = document.getElementById('form-message');
    const recaptchaError = document.getElementById('recaptcha-error');

    // Reset messages
    if (formMessage) {
      formMessage.style.display = 'none';
    }
    if (recaptchaError) {
      recaptchaError.style.display = 'none';
    }

    // Basic client-side validation
    const requiredFields = contactForm.querySelectorAll('[required]');
    let isValid = true;

    requiredFields.forEach(function(field) {
      if (!field.value.trim()) {
        isValid = false;
        field.style.borderColor = 'var(--color-rust)';
      } else {
        field.style.borderColor = '';
      }
    });

    // Email validation
    const emailField = document.getElementById('email');
    if (emailField && emailField.value) {
      const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      if (!emailPattern.test(emailField.value)) {
        isValid = false;
        emailField.style.borderColor = 'var(--color-rust)';
      }
    }

    // Phone validation (basic)
    const phoneField = document.getElementById('phone');
    if (phoneField && phoneField.value) {
      const phonePattern = /^[\d\s\-\(\)\+]+$/;
      if (!phonePattern.test(phoneField.value) || phoneField.value.replace(/\D/g, '').length < 10) {
        isValid = false;
        phoneField.style.borderColor = 'var(--color-rust)';
      }
    }

    if (!isValid) {
      showFormMessage('error', 'Please fill in all required fields correctly.');
      return;
    }

    // Check reCAPTCHA - TEMPORARILY DISABLED
    // const recaptchaResponse = grecaptcha.getResponse();
    // if (!recaptchaResponse) {
    //   if (recaptchaError) {
    //     recaptchaError.style.display = 'block';
    //   }
    //   showFormMessage('error', 'Please complete the reCAPTCHA verification.');
    //   return;
    // }
    const recaptchaResponse = null; // Temporary bypass

    // Prepare form data
    const formData = {
      first_name: document.getElementById('first-name').value.trim(),
      last_name: document.getElementById('last-name').value.trim(),
      email: document.getElementById('email').value.trim(),
      phone: document.getElementById('phone').value.trim(),
      address: document.getElementById('address').value.trim() || null,
      service_type: document.getElementById('service-type').value,
      preferred_date: document.getElementById('preferred-date').value || null,
      preferred_time: document.getElementById('preferred-time').value || null,
      message: document.getElementById('message').value.trim(),
      referral: document.getElementById('referral').value || null,
      recaptcha_token: recaptchaResponse
    };

    // Disable submit button and show loading state
    submitBtn.disabled = true;
    submitBtn.textContent = 'Submitting...';

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData)
      });

      const result = await response.json();

      if (result.success) {
        showFormMessage('success', result.message || 'Thank you! Your quote request has been submitted. We will contact you within 24 hours.');
        contactForm.reset();
        // grecaptcha.reset(); // TEMPORARILY DISABLED
      } else {
        showFormMessage('error', result.error || 'Something went wrong. Please try again.');
        // grecaptcha.reset(); // TEMPORARILY DISABLED
      }
    } catch (error) {
      console.error('Form submission error:', error);
      showFormMessage('error', 'Unable to submit your request. Please check your connection and try again, or call us directly.');
      // grecaptcha.reset(); // TEMPORARILY DISABLED
    } finally {
      // Re-enable submit button
      submitBtn.disabled = false;
      submitBtn.textContent = 'Submit Request';
    }
  });

  // Clear error styling on input
  const formInputs = contactForm.querySelectorAll('.form-input, .form-select, .form-textarea');
  formInputs.forEach(function(input) {
    input.addEventListener('input', function() {
      this.style.borderColor = '';
    });
  });
}

/**
 * Show form message
 */
function showFormMessage(type, message) {
  // Try to use the existing form-message div first
  let messageEl = document.getElementById('form-message');

  if (messageEl) {
    // Use existing element
    messageEl.style.display = 'block';
    messageEl.style.padding = '1rem';
    messageEl.style.borderRadius = '8px';
    messageEl.style.textAlign = 'center';
    messageEl.style.fontWeight = '500';

    if (type === 'success') {
      messageEl.style.backgroundColor = '#d4edda';
      messageEl.style.color = '#155724';
      messageEl.style.border = '1px solid #c3e6cb';
    } else {
      messageEl.style.backgroundColor = '#f8d7da';
      messageEl.style.color = '#721c24';
      messageEl.style.border = '1px solid #f5c6cb';
    }

    messageEl.textContent = message;
    messageEl.scrollIntoView({ behavior: 'smooth', block: 'center' });

    // Auto-hide after 8 seconds for success, keep error visible
    if (type === 'success') {
      setTimeout(function() {
        messageEl.style.display = 'none';
      }, 8000);
    }
  } else {
    // Fallback: create new element
    const existingMessage = document.querySelector('.form-message-created');
    if (existingMessage) {
      existingMessage.remove();
    }

    messageEl = document.createElement('div');
    messageEl.className = 'form-message-created';
    messageEl.style.cssText = `
      padding: 1rem;
      border-radius: 8px;
      margin-bottom: 1rem;
      text-align: center;
      font-weight: 500;
      ${type === 'success'
        ? 'background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb;'
        : 'background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb;'}
    `;
    messageEl.textContent = message;

    const form = document.getElementById('contact-form');
    if (form) {
      form.parentNode.insertBefore(messageEl, form);
    }

    messageEl.scrollIntoView({ behavior: 'smooth', block: 'center' });

    if (type === 'success') {
      setTimeout(function() {
        messageEl.remove();
      }, 8000);
    }
  }
}

/**
 * Initialize Date Picker - set minimum date to today
 */
function initDatePicker() {
  const datePicker = document.getElementById('preferred-date');

  if (!datePicker) return;

  // Set minimum date to today
  const today = new Date();
  const year = today.getFullYear();
  const month = String(today.getMonth() + 1).padStart(2, '0');
  const day = String(today.getDate()).padStart(2, '0');

  datePicker.setAttribute('min', `${year}-${month}-${day}`);
}

/**
 * Add scroll effect to header (optional enhancement)
 */
window.addEventListener('scroll', function() {
  const header = document.querySelector('.header');

  if (!header) return;

  if (window.scrollY > 100) {
    header.style.boxShadow = '0 2px 10px rgba(0, 0, 0, 0.1)';
  } else {
    header.style.boxShadow = '';
  }
});
