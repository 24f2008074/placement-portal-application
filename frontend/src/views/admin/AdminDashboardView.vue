<template>
  <div>
    <h2 class="mb-4">Admin Dashboard</h2>

    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else class="row g-4">
      <div class="col-md-4">
        <div class="card text-center shadow-sm border-primary">
          <div class="card-body py-5">
            <h1 class="display-4 fw-bold text-primary">{{ stats.total_students }}</h1>
            <h5 class="text-muted">Registered Students</h5>
          </div>
        </div>
      </div>
      
      <div class="col-md-4">
        <div class="card text-center shadow-sm border-success">
          <div class="card-body py-5">
            <h1 class="display-4 fw-bold text-success">{{ stats.total_approved_companies }}</h1>
            <h5 class="text-muted">Approved Companies</h5>
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card text-center shadow-sm border-info">
          <div class="card-body py-5">
            <h1 class="display-4 fw-bold text-info">{{ stats.total_drives }}</h1>
            <h5 class="text-muted">Total Placement Drives</h5>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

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
    loading.value = false;
  }
});
</script>