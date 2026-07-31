/* Smart Garage — Invoice JS
   Print helpers, filter tabs, payment status toggle */

document.addEventListener('DOMContentLoaded', function () {

  // --- Filter Tab Highlighting ---
  document.querySelectorAll('.filter-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      document.querySelectorAll('.filter-btn').forEach(function (b) {
        b.style.background = '';
        b.style.color = '';
        b.classList.remove('active');
      });
      this.style.background = 'var(--accent-gradient)';
      this.style.color = 'white';
      this.classList.add('active');
    });
  });

  // Init first filter button as active
  const firstBtn = document.querySelector('.filter-btn');
  if (firstBtn) {
    firstBtn.style.background = 'var(--accent-gradient)';
    firstBtn.style.color = 'white';
  }

  // --- Print Invoice shortcut (Ctrl+P / Cmd+P passthrough is fine, but add button click support) ---
  const printBtn = document.getElementById('printInvoiceBtn');
  if (printBtn) {
    printBtn.addEventListener('click', function () {
      window.print();
    });
  }

  // --- Confirm before marking payment status ---
  const statusForm = document.getElementById('paymentStatusForm');
  if (statusForm) {
    statusForm.addEventListener('submit', function (e) {
      const status = statusForm.querySelector('[name="payment_status"]').value;
      if (!confirm(`Mark this invoice as "${status}"?`)) {
        e.preventDefault();
      }
    });
  }
});
