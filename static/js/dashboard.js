/* Smart Garage — Dashboard JS
   Animated KPI counters + mini-chart rendering helpers */

document.addEventListener('DOMContentLoaded', function () {
  // Animate all KPI number elements
  animateCounters();

  // Auto-dismiss flash alerts after 5 seconds
  setTimeout(function () {
    document.querySelectorAll('.alert').forEach(function (el) {
      el.style.transition = 'opacity 0.5s ease';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 500);
    });
  }, 5000);

  // Highlight active sidebar link based on current path
  highlightActiveSidebarLink();
});

/**
 * Animates numbers from 0 to their final value for all [data-count] elements.
 */
function animateCounters() {
  document.querySelectorAll('[data-count]').forEach(function (el) {
    const target = parseFloat(el.dataset.count) || 0;
    const isCurrency = el.dataset.currency === 'true';
    const duration = 900;
    const steps = 40;
    const increment = target / steps;
    let current = 0;
    let step = 0;

    const timer = setInterval(function () {
      step++;
      current = step >= steps ? target : current + increment;
      if (isCurrency) {
        el.textContent = '₹' + current.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      } else {
        el.textContent = Math.round(current).toLocaleString();
      }
      if (step >= steps) clearInterval(timer);
    }, duration / steps);
  });
}

/**
 * Adds an 'active' visual style to the current sidebar nav link.
 */
function highlightActiveSidebarLink() {
  const path = window.location.pathname;
  document.querySelectorAll('.sidebar-menu a').forEach(function (link) {
    const href = link.getAttribute('href');
    if (href && path.startsWith(href) && href !== '/') {
      link.style.background = 'var(--accent-gradient)';
      link.style.color = 'white';
      link.style.boxShadow = 'var(--shadow-glow)';
    } else if (href === '/' && path === '/') {
      link.style.background = 'var(--accent-gradient)';
      link.style.color = 'white';
    }
  });
}
