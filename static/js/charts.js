/* Smart Garage — Charts JS
   Dashboard sparkline and mini-chart utilities */

/**
 * Renders a small sparkline / line chart inside a canvas element.
 * @param {string} canvasId - The ID of the <canvas> element.
 * @param {number[]} data   - Array of numeric data points.
 * @param {string} color    - Line/fill colour (CSS colour string).
 * @param {string[]} labels - Optional labels for each data point.
 */
function renderSparkline(canvasId, data, color = '#3b82f6', labels = []) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  new Chart(canvas, {
    type: 'line',
    data: {
      labels: labels.length ? labels : data.map((_, i) => i + 1),
      datasets: [{
        data: data,
        borderColor: color,
        backgroundColor: color.replace(')', ', 0.12)').replace('rgb', 'rgba'),
        borderWidth: 2,
        pointRadius: 0,
        tension: 0.4,
        fill: true
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { enabled: false } },
      scales: {
        x: { display: false },
        y: { display: false }
      },
      animation: { duration: 1000, easing: 'easeInOutQuart' }
    }
  });
}

/**
 * Renders a compact doughnut gauge for a given percentage value.
 * @param {string} canvasId
 * @param {number} value    - 0-100
 * @param {string} color    - Accent colour for filled arc
 */
function renderGauge(canvasId, value, color = '#10b981') {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  new Chart(canvas, {
    type: 'doughnut',
    data: {
      datasets: [{
        data: [value, 100 - value],
        backgroundColor: [color, 'rgba(255,255,255,0.06)'],
        borderWidth: 0,
        hoverOffset: 0
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '72%',
      plugins: { legend: { display: false }, tooltip: { enabled: false } },
      animation: { duration: 1200, easing: 'easeInOutBack' }
    }
  });
}

/**
 * Shortcut: render a grouped bar chart.
 * @param {string} canvasId
 * @param {string[]} labels
 * @param {Object[]} datasets  - Array of { label, data, color }
 */
function renderGroupedBar(canvasId, labels, datasets) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  new Chart(canvas, {
    type: 'bar',
    data: {
      labels,
      datasets: datasets.map(ds => ({
        label: ds.label,
        data: ds.data,
        backgroundColor: ds.color || 'rgba(59,130,246,0.7)',
        borderColor: ds.borderColor || '#3b82f6',
        borderWidth: 1,
        borderRadius: 5
      }))
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#94a3b8', font: { family: 'Inter' } } }
      },
      scales: {
        x: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } },
        y: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } }
      }
    }
  });
}
