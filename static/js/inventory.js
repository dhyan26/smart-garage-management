// Inventory search & reorder alert highlights
document.addEventListener('DOMContentLoaded', function() {
    const partSearch = document.getElementById('partSearch');
    if (partSearch) {
        partSearch.addEventListener('input', function() {
            const query = this.value.toLowerCase();
            const rows = document.querySelectorAll('#inventoryTable tbody tr');
            rows.forEach(row => {
                const text = row.innerText.toLowerCase();
                row.style.display = text.includes(query) ? '' : 'none';
            });
        });
    }
});
