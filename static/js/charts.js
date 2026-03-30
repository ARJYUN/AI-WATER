/*  charts.js — Chart.js initialisation for AquaCore  */

const TEAL   = '#00d4aa';
const CYAN   = '#00b8d9';
const AMBER  = '#ffb703';
const ROSE   = '#ff4d6d';
const PURPLE = '#9f7aea';
const BLUE   = '#63b3ed';

const PALETTE = [TEAL, CYAN, AMBER, ROSE, PURPLE, BLUE,
                 '#f687b3', '#68d391', '#fc8181', '#76e4f7'];

const gridColor  = 'rgba(255,255,255,0.05)';
const tickColor  = '#4d6280';
const fontFamily = "'Inter', sans-serif";

Chart.defaults.color = '#8fa3c8';
Chart.defaults.font.family = fontFamily;

/* ── Generic helper to build responsive Chart defaults ─────────── */
function baseOptions(extraScales = {}) {
  return {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: 'index', intersect: false },
    plugins: {
      legend: {
        labels: {
          color: '#8fa3c8',
          boxWidth: 12,
          font: { size: 12, family: fontFamily }
        }
      },
      tooltip: {
        backgroundColor: 'rgba(15,31,61,0.95)',
        borderColor: 'rgba(0,212,170,0.3)',
        borderWidth: 1,
        titleColor: '#e8f0fe',
        bodyColor: '#8fa3c8',
        padding: 12,
        cornerRadius: 8,
      }
    },
    scales: {
      x: {
        grid:  { color: gridColor },
        ticks: { color: tickColor, font: { size: 11 } },
        ...extraScales.x
      },
      y: {
        grid:  { color: gridColor },
        ticks: { color: tickColor, font: { size: 11 } },
        ...extraScales.y
      },
      ...extraScales
    }
  };
}

/* ══════════════════════════════════════════════════════════════
   DASHBOARD — Water Trend (Line)
═══════════════════════════════════════════════════════════════ */
async function initWaterTrendChart() {
  const ctx = document.getElementById('waterTrendChart');
  if (!ctx) return;

  const res  = await fetch('/api/dashboard/water-trend');
  const data = await res.json();

  // Collect all unique dates, sorted
  const allDates = [...new Set(
    Object.values(data).flatMap(d => Object.keys(d))
  )].sort();

  const datasets = Object.entries(data).map(([name, dateMap], i) => ({
    label: name,
    data:  allDates.map(d => dateMap[d] ?? null),
    borderColor:     PALETTE[i % PALETTE.length],
    backgroundColor: PALETTE[i % PALETTE.length] + '20',
    borderWidth: 2,
    pointRadius: 2,
    pointHoverRadius: 5,
    tension: 0.4,
    fill: false,
    spanGaps: true,
  }));

  new Chart(ctx, {
    type: 'line',
    data: { labels: allDates, datasets },
    options: baseOptions()
  });
}

/* ══════════════════════════════════════════════════════════════
   DASHBOARD — Workload Water (Bar)
═══════════════════════════════════════════════════════════════ */
async function initWorkloadWaterChart() {
  const ctx = document.getElementById('workloadWaterChart');
  if (!ctx) return;

  const res  = await fetch('/api/dashboard/workload-water');
  const data = await res.json();

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels:   Object.keys(data),
      datasets: [{
        label: 'Litres Used',
        data:  Object.values(data),
        backgroundColor: PALETTE.slice(0, Object.keys(data).length).map(c => c + 'cc'),
        borderColor:     PALETTE.slice(0, Object.keys(data).length),
        borderWidth: 1,
        borderRadius: 6,
      }]
    },
    options: baseOptions()
  });
}

/* ══════════════════════════════════════════════════════════════
   REPORTS — Monthly Trend (Line)
═══════════════════════════════════════════════════════════════ */
async function initMonthlyTrendChart() {
  const ctx = document.getElementById('monthlyTrendChart');
  if (!ctx) return;

  const res  = await fetch('/api/reports/monthly-trend');
  const data = await res.json();

  const allMonths = [...new Set(
    Object.values(data).flatMap(d => Object.keys(d))
  )].sort();

  const datasets = Object.entries(data).map(([name, monthMap], i) => ({
    label: name,
    data:  allMonths.map(m => monthMap[m] ?? null),
    borderColor:     PALETTE[i % PALETTE.length],
    backgroundColor: PALETTE[i % PALETTE.length] + '20',
    borderWidth: 2,
    pointRadius: 4,
    tension: 0.4,
    fill: false,
    spanGaps: true,
  }));

  new Chart(ctx, {
    type: 'line',
    data: { labels: allMonths, datasets },
    options: baseOptions()
  });
}

/* ══════════════════════════════════════════════════════════════
   REPORTS — Cooling Efficiency vs Usage (Bar)
═══════════════════════════════════════════════════════════════ */
async function initCoolingChart() {
  const ctx = document.getElementById('coolingChart');
  if (!ctx) return;

  const res  = await fetch('/api/reports/cooling-efficiency');
  const data = await res.json();

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels:   data.map(r => r.name),
      datasets: [
        {
          label: 'Efficiency (%)',
          data:  data.map(r => r.efficiency),
          backgroundColor: TEAL + 'aa',
          borderColor: TEAL,
          borderWidth: 1,
          borderRadius: 6,
          yAxisID: 'y',
        },
        {
          label: 'Total Water (L)',
          data:  data.map(r => r.total),
          backgroundColor: CYAN + '55',
          borderColor: CYAN,
          borderWidth: 1,
          borderRadius: 6,
          yAxisID: 'y1',
        }
      ]
    },
    options: {
      ...baseOptions(),
      scales: {
        x:  { grid: { color: gridColor }, ticks: { color: tickColor } },
        y:  { grid: { color: gridColor }, ticks: { color: tickColor }, position: 'left',
              title: { display: true, text: 'Efficiency %', color: TEAL } },
        y1: { grid: { display: false },  ticks: { color: tickColor }, position: 'right',
              title: { display: true, text: 'Water (L)', color: CYAN } },
      }
    }
  });
}

/* ══════════════════════════════════════════════════════════════
   REPORTS — Workload Type Pie
═══════════════════════════════════════════════════════════════ */
async function initWorkloadPieChart() {
  const ctx = document.getElementById('workloadPieChart');
  if (!ctx) return;

  const res  = await fetch('/api/reports/workload-breakdown');
  const data = await res.json();

  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels:   Object.keys(data),
      datasets: [{
        data:            Object.values(data),
        backgroundColor: PALETTE.slice(0, Object.keys(data).length).map(c => c + 'cc'),
        borderColor:     PALETTE.slice(0, Object.keys(data).length),
        borderWidth: 2,
        hoverOffset: 10,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'right',
          labels: { color: '#8fa3c8', boxWidth: 12, font: { size: 12 } }
        },
        tooltip: {
          backgroundColor: 'rgba(15,31,61,0.95)',
          borderColor: 'rgba(0,212,170,0.3)',
          borderWidth: 1,
          titleColor: '#e8f0fe',
          bodyColor: '#8fa3c8',
          padding: 12,
          cornerRadius: 8,
        }
      }
    }
  });
}

/* ── Live search filtering ─────────────────────────────────── */
function initTableSearch(inputId, tableId) {
  const input = document.getElementById(inputId);
  const table = document.getElementById(tableId);
  if (!input || !table) return;

  input.addEventListener('input', () => {
    const q = input.value.toLowerCase();
    table.querySelectorAll('tbody tr').forEach(row => {
      row.style.display = row.textContent.toLowerCase().includes(q) ? '' : 'none';
    });
  });
}

/* ── Modal helpers ─────────────────────────────────────────── */
function openModal(id) {
  document.getElementById(id)?.classList.add('open');
}
function closeModal(id) {
  document.getElementById(id)?.classList.remove('open');
}

// Close on overlay click
document.addEventListener('click', e => {
  if (e.target.classList.contains('modal-overlay')) {
    e.target.classList.remove('open');
  }
});

/* ── Flash message auto-dismiss ────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity 0.5s';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 500);
    }, 5000);

    el.querySelector('.flash-close')?.addEventListener('click', () => el.remove());
  });

  // Init all charts
  initWaterTrendChart();
  initWorkloadWaterChart();
  initMonthlyTrendChart();
  initCoolingChart();
  initWorkloadPieChart();

  // Search bars
  initTableSearch('dcSearch',       'dcTable');
  initTableSearch('workloadSearch', 'workloadTable');
  initTableSearch('waterSearch',    'waterTable');
  initTableSearch('coolingSearch',  'coolingTable');
  initTableSearch('userSearch',     'userTable');
  initTableSearch('logSearch',      'logsTable');
  initTableSearch('monSearch',      'monTable');
});
