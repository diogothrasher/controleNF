/**
 * SECON User Feedback System
 * Handles loading states, toast notifications, and error messages
 *
 * Features:
 * - Loading spinners on form submission
 * - Toast notifications for success/error
 * - HTMX integration (auto-loading states)
 * - Empty state handling
 * - Auto-dismiss after delay
 */

class FeedbackManager {
  constructor() {
    this.toastContainer = null;
    this.setupToastContainer();
    this.setupEventListeners();
    this.setupHTMXIntegration();
  }

  /**
   * Create toast notification container
   */
  setupToastContainer() {
    if (document.querySelector('.toast-container')) {
      this.toastContainer = document.querySelector('.toast-container');
      return;
    }

    const container = document.createElement('div');
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    container.setAttribute('aria-live', 'polite');
    container.setAttribute('aria-atomic', 'true');
    document.body.appendChild(container);
    this.toastContainer = container;
  }

  /**
   * Show loading spinner on form submit
   */
  setupEventListeners() {
    document.addEventListener('submit', (event) => {
      const form = event.target;
      if (!form.classList.contains('form')) return;

      this.showFormLoading(form);
    });

    // Handle form success/error callbacks
    document.addEventListener('htmx:responseError', (event) => {
      this.handleFormError(event);
    });

    document.addEventListener('htmx:afterSwap', (event) => {
      this.handleFormSuccess(event);
    });
  }

  /**
   * Setup HTMX integration for loading indicators
   */
  setupHTMXIntegration() {
    if (typeof htmx !== 'undefined') {
      // Auto-show loading spinner on HTMX requests
      document.addEventListener('htmx:xhr:loadstart', (event) => {
        const target = event.detail.xhr.responseURL;
        const elements = document.querySelectorAll('[hx-indicator]');
        elements.forEach(el => {
          const indicator = document.querySelector(el.getAttribute('hx-indicator'));
          if (indicator) {
            indicator.style.display = 'inline-block';
          }
        });
      });

      // Hide loading spinner when HTMX request completes
      document.addEventListener('htmx:xhr:loadend', (event) => {
        const elements = document.querySelectorAll('[hx-indicator]');
        elements.forEach(el => {
          const indicator = document.querySelector(el.getAttribute('hx-indicator'));
          if (indicator) {
            indicator.style.display = 'none';
          }
        });
      });
    }
  }

  /**
   * Show loading state on form submit
   */
  showFormLoading(form) {
    const submitBtn = form.querySelector('button[type="submit"]');
    if (!submitBtn) return;

    const submitText = form.querySelector('.submit-text');
    const submitSpinner = form.querySelector('.submit-spinner');

    if (submitText) submitText.style.display = 'none';
    if (submitSpinner) submitSpinner.style.display = 'inline-block';

    // Disable submit button
    submitBtn.disabled = true;
  }

  /**
   * Reset form loading state
   */
  hideFormLoading(form) {
    const submitBtn = form.querySelector('button[type="submit"]');
    if (!submitBtn) return;

    const submitText = form.querySelector('.submit-text');
    const submitSpinner = form.querySelector('.submit-spinner');

    if (submitText) submitText.style.display = 'inline';
    if (submitSpinner) submitSpinner.style.display = 'none';

    // Re-enable submit button
    submitBtn.disabled = false;
  }

  /**
   * Handle form error response
   */
  handleFormError(event) {
    const xhr = event.detail.xhr;
    const target = event.detail.target;

    // Find parent form
    const form = target.closest('form') || document.querySelector('form.form');
    if (form) {
      this.hideFormLoading(form);
    }

    // Show error toast
    const message = xhr.status === 0
      ? 'Erro de conexão. Verifique sua internet.'
      : `Erro: ${xhr.status} ${xhr.statusText}`;

    this.showToast(message, 'danger');
  }

  /**
   * Handle successful form submission
   */
  handleFormSuccess(event) {
    const target = event.detail.target;

    // Find parent form
    const form = target.closest('form') || document.querySelector('form.form');
    if (form) {
      this.hideFormLoading(form);
    }

    // Show success toast
    this.showToast('Operação realizada com sucesso!', 'success');
  }

  /**
   * Show toast notification
   * @param {string} message - Notification message
   * @param {string} type - Type: success, danger, warning, info
   * @param {number} duration - Auto-dismiss delay in ms (0 = no auto-dismiss)
   */
  showToast(message, type = 'info', duration = 3000) {
    const toastId = `toast-${Date.now()}`;

    const toastHTML = `
      <div class="toast align-items-center text-white bg-${this.getToastBgClass(type)} border-0"
           role="alert" aria-live="assertive" aria-atomic="true" id="${toastId}">
        <div class="d-flex">
          <div class="toast-body d-flex align-items-center gap-2">
            <span class="toast-icon">${this.getToastIcon(type)}</span>
            <span>${message}</span>
          </div>
          <button type="button" class="btn-close btn-close-white me-2 m-auto"
                  data-bs-dismiss="toast" aria-label="Close"></button>
        </div>
      </div>
    `;

    // Add toast to container
    this.toastContainer.insertAdjacentHTML('beforeend', toastHTML);
    const toastEl = document.getElementById(toastId);

    // Initialize Bootstrap toast
    const toast = new bootstrap.Toast(toastEl, {
      autohide: duration > 0,
      delay: duration
    });

    // Show toast
    toast.show();

    // Remove from DOM after hidden
    toastEl.addEventListener('hidden.bs.toast', () => {
      toastEl.remove();
    });

    return toast;
  }

  /**
   * Get Bootstrap color class for toast background
   */
  getToastBgClass(type) {
    const typeMap = {
      'success': 'success',
      'danger': 'danger',
      'error': 'danger',
      'warning': 'warning',
      'info': 'info'
    };
    return typeMap[type] || 'info';
  }

  /**
   * Get icon for toast type
   */
  getToastIcon(type) {
    const iconMap = {
      'success': '✓',
      'danger': '✕',
      'error': '✕',
      'warning': '⚠',
      'info': 'ℹ'
    };
    return iconMap[type] || 'ℹ';
  }

  /**
   * Show empty state message
   */
  showEmptyState(container, message = 'Nenhum resultado encontrado') {
    container.innerHTML = `
      <div class="text-center py-5">
        <div class="mb-3">
          <i class="bi bi-inbox" style="font-size: 3rem; color: var(--color-gray-400);"></i>
        </div>
        <h5 class="text-muted">${message}</h5>
        <p class="text-muted small">Tente ajustar seus critérios de busca</p>
      </div>
    `;
  }

  /**
   * Show loading state in container
   */
  showLoadingState(container) {
    container.innerHTML = `
      <div class="text-center py-5">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Carregando...</span>
        </div>
        <p class="text-muted mt-2 small">Carregando dados...</p>
      </div>
    `;
  }

  /**
   * Show error state in container
   */
  showErrorState(container, error = 'Erro ao carregar') {
    container.innerHTML = `
      <div class="alert alert-danger" role="alert">
        <h5 class="alert-heading">Erro</h5>
        <p>${error}</p>
        <hr>
        <small>Por favor, tente novamente mais tarde.</small>
      </div>
    `;
  }
}

/**
 * Initialize on DOM ready
 */
document.addEventListener('DOMContentLoaded', () => {
  window.feedbackManager = new FeedbackManager();
});

/**
 * Export for use in other modules
 */
if (typeof module !== 'undefined' && module.exports) {
  module.exports = FeedbackManager;
}
