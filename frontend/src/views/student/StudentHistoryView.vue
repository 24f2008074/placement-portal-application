<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2>My Application History</h2>
      <button class="btn btn-outline-primary" @click="exportHistory" :disabled="isExporting">
        <span v-if="isExporting" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
        {{ isExporting ? 'Exporting...' : 'Export to CSV' }}
      </button>
    </div>

    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else-if="applications.length === 0" class="alert alert-info">
      You haven't applied to any placement drives yet.
    </div>

    <div v-else class="card shadow-sm">
      <div class="table-responsive">
        <table class="table table-hover table-striped mb-0">
          <thead class="table-dark">
            <tr>
              <th>Date Applied</th>
              <th>Company</th>
              <th>Job Title</th>
              <th>Status</th>
              <th>HR Remarks</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in applications" :key="app.id">
              <td>{{ new Date(app.applied_on).toLocaleDateString() }}</td>
              <td>
                <a href="#" class="text-info text-decoration-none fw-bold" @click.prevent="openCompanyModal(app.company_id)">
                  <i class="fas fa-building me-1"></i> {{ app.company_name }}
                </a>
              </td>
              <td>{{ app.job_title }}</td>
              <td>
                <span :class="getStatusBadgeClass(app.status)">
                  {{ app.status.toUpperCase() }}
                </span>
                
                <div v-if="app.interview_date" class="mt-2 small p-2 bg-light border rounded">
                  <strong class="text-primary"><i class="fas fa-video me-1"></i> Round {{ app.interview_round }}</strong><br>
                  {{ new Date(app.interview_date).toLocaleDateString() }} at {{ app.interview_time }}<br>
                  <a v-if="app.interview_mode === 'online'" :href="app.meeting_link_or_venue" target="_blank" class="text-decoration-none">Join Meeting</a>
                  <span v-else class="text-muted"><i class="fas fa-map-pin me-1"></i> {{ app.meeting_link_or_venue }}</span>
                </div>
                <div v-if="app.has_offer" class="mt-3 p-3 border border-success rounded bg-light shadow-sm">
                  <h6 class="text-success fw-bold mb-2"><i class="fas fa-trophy me-2"></i>Offer Received!</h6>
                  <ul class="list-unstyled small mb-3">
                    <li class="mb-1"><strong>Package:</strong> ₹{{ app.offer_salary.toLocaleString('en-IN') }}</li>
                    <li><strong>Joining Date:</strong> {{ new Date(app.offer_joining_date).toLocaleDateString() }}</li>
                  </ul>
                  <a :href="app.offer_url" target="_blank" class="btn btn-sm btn-success w-100">
                    <i class="fas fa-download me-1"></i> Download Offer Letter
                  </a>
                </div>
              </td>
              <td class="text-muted fst-italic">{{ app.remark || '-' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
  <div v-if="activeCompany" class="modal-backdrop fade show"></div>
    <div v-if="activeCompany" class="modal fade show d-block" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-dark text-white">
            <h5 class="modal-title"><i class="fas fa-building me-2"></i>{{ activeCompany.company_name }}</h5>
            <button type="button" class="btn-close btn-close-white" @click="activeCompany = null"></button>
          </div>
          <div class="modal-body">
            <p><strong>Industry:</strong> {{ activeCompany.industry || 'N/A' }}</p>
            <p><strong>Description:</strong><br>{{ activeCompany.company_description || 'No description provided.' }}</p>
            <hr>
            <a v-if="activeCompany.website" :href="activeCompany.website" target="_blank" class="btn btn-outline-dark btn-sm w-100">Visit Website</a>
          </div>
        </div>
      </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const applications = ref([]);
const loading = ref(true);
const isExporting = ref(false);

onMounted(async () => {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/applications", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      applications.value = await response.json();
    }
  } catch (err) {
    console.error("Failed to load history", err);
  } finally {
    loading.value = false;
  }
});

function getStatusBadgeClass(status) {
  const map = {
    'applied': 'badge bg-secondary',
    'shortlisted': 'badge bg-info text-dark',
    'waiting': 'badge bg-warning text-dark',
    'selected': 'badge bg-success',
    'rejected': 'badge bg-danger'
  };
  return map[status] || 'badge bg-secondary';
}

async function exportHistory() {
  isExporting.value = true;
  const token = sessionStorage.getItem('token');
  
  try {
    const response = await fetch("http://localhost:5000/api/student/export-history", {
      method: "POST",
      headers: { "Authentication-Token": token }
    });
    const data = await response.json();
    alert(data.message); // "Export job has been triggered..."
  } catch (err) {
    alert("Failed to trigger export.");
  } finally {
    isExporting.value = false;
  }
}
const activeCompany = ref(null);

async function openCompanyModal(companyId) {
  const token = sessionStorage.getItem('token');
  const response = await fetch(`http://localhost:5000/api/company/${companyId}`, { 
    headers: { "Authentication-Token": token } 
  });
  if (response.ok) activeCompany.value = await response.json();
}
</script>