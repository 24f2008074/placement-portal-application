<template>
  <div>
    <h2 class="mb-4">Admin Dashboard</h2>

    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else>
      <div class="row g-4 mb-5">
        <div class="col-md-4">
          <div class="card text-center shadow-sm border-primary">
            <div class="card-body py-4">
              <h1 class="display-4 fw-bold text-primary">{{ stats.total_students }}</h1>
              <h5 class="text-muted">Registered Students</h5>
            </div>
          </div>
        </div>
        
        <div class="col-md-4">
          <div class="card text-center shadow-sm border-success">
            <div class="card-body py-4">
              <h1 class="display-4 fw-bold text-success">{{ stats.total_approved_companies }}</h1>
              <h5 class="text-muted">Approved Companies</h5>
            </div>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card text-center shadow-sm border-info">
            <div class="card-body py-4">
              <h1 class="display-4 fw-bold text-info">{{ stats.total_drives }}</h1>
              <h5 class="text-muted">Total Placement Drives</h5>
            </div>
          </div>
        </div>
      </div>

      <div class="row g-4">
        <div class="col-md-7">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-header bg-white border-bottom">
              <h5 class="mb-0 text-secondary"><i class="fas fa-chart-bar me-2"></i>Platform Overview</h5>
            </div>
            <div class="card-body p-4">
              <canvas id="adminChart" height="180"></canvas>
            </div>
          </div>
        </div>

        <div class="col-md-5">
          <div class="card shadow-sm border-0 h-100">
            <div class="card-header bg-white border-bottom">
              <h5 class="mb-0 text-secondary"><i class="fas fa-chart-pie me-2"></i>Application Status Breakdown</h5>
            </div>
            <div class="card-body p-4 d-flex flex-column align-items-center justify-content-center">
              <canvas id="appStatusChart" style="max-height: 220px;"></canvas>
              
              <div class="mt-4 text-center">
                <span class="badge bg-success rounded-pill px-4 py-2 fs-6 shadow-sm">
                  <i class="fas fa-file-contract me-2"></i>{{ stats.total_offers || 0 }} Official Offers Generated
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue';
import Chart from 'chart.js/auto'; // <-- Import Chart.js

const stats = ref({
  total_students: 0,
  total_approved_companies: 0,
  total_drives: 0
});
const loading = ref(true);

onMounted(async () => {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/admin/dashboard-stats", {
      headers: { "Authentication-Token": token }
    });
    
    if (response.ok) {
      stats.value = await response.json();
    }
  } catch (err) {
    console.error("Failed to fetch stats", err);
  } finally {
    // 1. Turn off the loading spinner FIRST so the canvas appears in the HTML
    loading.value = false;
    
    // 2. Wait exactly one tick for Vue to finish painting the canvas on the screen
    await nextTick();
    
    // 3. NOW draw the chart safely!
    renderChart();
  }
});

function renderChart() {
  const ctx = document.getElementById('adminChart');
  if (!ctx) return;
  
  new Chart(ctx, {
    type: 'bar', // You can change this to 'pie' or 'doughnut' later if you want!
    data: {
      labels: ['Students', 'Approved Companies', 'Placement Drives'],
      datasets: [{
        label: 'Total Count',
        data: [
          stats.value.total_students, 
          stats.value.total_approved_companies, 
          stats.value.total_drives
        ],
        backgroundColor: [
          'rgba(13, 110, 253, 0.7)', // Primary Blue
          'rgba(25, 135, 84, 0.7)',  // Success Green
          'rgba(13, 202, 240, 0.7)'  // Info Teal
        ],
        borderColor: [
          '#0d6efd',
          '#198754',
          '#0dcaf0'
        ],
        borderWidth: 1,
        borderRadius: 6 // Rounds the top of the bars!
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false } // Hides the legend since the labels are self-explanatory
      },
      scales: {
        y: { 
          beginAtZero: true, 
          ticks: { stepSize: 1 } // Forces the Y-axis to use whole numbers
        }
      }
    }
  
  });

  // --- SECOND CHART: Application Breakdown (Doughnut) ---
  const pieCtx = document.getElementById('appStatusChart');
  if (pieCtx && stats.value.app_stats) {
    new Chart(pieCtx, {
      type: 'doughnut',
      data: {
        labels: ['Applied', 'Shortlisted', 'Waiting', 'Selected', 'Rejected'],
        datasets: [{
          data: [
            stats.value.app_stats.applied,
            stats.value.app_stats.shortlisted,
            stats.value.app_stats.waiting,
            stats.value.app_stats.selected,
            stats.value.app_stats.rejected
          ],
          backgroundColor: [
            '#6c757d', // Secondary (Applied)
            '#0dcaf0', // Info (Shortlisted)
            '#ffc107', // Warning (Waiting)
            '#198754', // Success (Selected)
            '#dc3545'  // Danger (Rejected)
          ],
          borderWidth: 2,
          hoverOffset: 4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'right', // Moves the labels to the right side of the circle
          }
        }
      }
    });
  }
}
</script>