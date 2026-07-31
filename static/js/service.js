/* Smart Garage — Service JS
   Real-time part cost calculation + status updates */

document.addEventListener('DOMContentLoaded', function () {

  // --- Live Part Cost Preview on update_service page ---
  const partSelect = document.getElementById('inventory_id');
  const qtyInput = document.getElementById('part_quantity');
  const partCostPreview = document.getElementById('partCostPreview');

  // Part unit prices injected from template via data attributes
  if (partSelect) {
    partSelect.addEventListener('change', updatePartPreview);
  }
  if (qtyInput) {
    qtyInput.addEventListener('input', updatePartPreview);
  }

  function updatePartPreview() {
    if (!partSelect || !qtyInput || !partCostPreview) return;
    const selectedOption = partSelect.options[partSelect.selectedIndex];
    const unitPrice = parseFloat(selectedOption.dataset.price || 0);
    const qty = parseInt(qtyInput.value, 10) || 0;
    const total = unitPrice * qty;

    partCostPreview.textContent = `Line Total: $${total.toFixed(2)}`;
    partCostPreview.style.color = total > 0 ? 'var(--emerald-green)' : 'var(--text-muted)';
  }

  // --- Auto-submit status form on select change (optional convenience) ---
  const statusSelect = document.getElementById('service_status_select');
  if (statusSelect) {
    statusSelect.addEventListener('change', function () {
      const form = this.closest('form');
      if (form) {
        // Small delay to allow user to also change labor hours if needed
        setTimeout(() => {
          const confirmed = confirm(`Update service status to "${this.value}"?`);
          if (confirmed) form.submit();
        }, 200);
      }
    });
  }

  // --- Confirm dangerous status change to Cancelled ---
  document.querySelectorAll('form[data-status-form]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      const statusVal = form.querySelector('[name="status"]');
      if (statusVal && statusVal.value === 'Cancelled') {
        if (!confirm('Are you sure you want to cancel this job card? This cannot be undone easily.')) {
          e.preventDefault();
        }
      }
    });
  });
});
