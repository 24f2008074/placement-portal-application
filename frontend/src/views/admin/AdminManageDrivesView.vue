<template>
  <div>
    <h2 class="mb-4">Manage Placement Drives</h2>

    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else class="card shadow-sm">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-dark">
            <tr>
              <th>Drive Name</th>
              <th>Company ID</th>
              <th>Package</th>
              <th>Deadline</th>
              <th>Current Status</th>
              <th>Admin Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="drive in drives" :key="drive.id">
              <td>
                <strong>{{ drive.job_title }}</strong><br>
                <small class="text-muted">{{ drive.drive_name }}</small>
              </td>
              <td>#{{ drive.company_id }}</td>
              <td>{{ drive.salary_package }} {{ drive.package_currency }}</td>
              <td>{{ new Date(drive.application_deadline).toLocaleDateString() }}</td>
              <td>
                <span :class="getStatusBadgeClass(drive.status)">{{ drive.status.toUpperCase() }}</span>
              </td>
              <td>
                <div class="input-group input-group-sm" style="width: 200px;">
                  <select class="form-select" v-model="drive.newStatus">
                    <option value="upcoming" class="text-success fw-bold">Approve</option>
                    <option value="cancelled" class="text-danger fw-bold">Reject</option>
                  </select>
                  <button class="btn btn-primary" @click="updateDriveStatus(drive)">Set</button>
                </div>
              </td>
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

const drives = ref([]);
const loading = ref(true);

onMounted(async () => {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/drives", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      const data = await response.json();
      drives.value = data.map(d => ({ ...d, newStatus: d.status }));
    }
  } catch (err) {
    console.error("Failed to load drives", err);
  } finally {
    loading.value = false;
  }
});

function getStatusBadgeClass(status) {
  const map = {
    'pending': 'badge bg-warning text-dark',
    'upcoming': 'badge bg-success', // Now represents "Approved"
    'ongoing': 'badge bg-primary',
    'completed': 'badge bg-secondary',
    'cancelled': 'badge bg-danger' // Now represents "Rejected"
  };
  return map[status] || 'badge bg-secondary';
}

async function updateDriveStatus(drive) {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch(`http://localhost:5000/api/admin/drives/${drive.id}/status`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        "Authentication-Token": token
      },
      body: JSON.stringify({ status: drive.newStatus })
    });
    
    if (response.ok) {
      drive.status = drive.newStatus;
      alert("Drive status updated successfully.");
    } else {
      const data = await response.json();
      alert(`Failed: ${data.message}`);
    }
  } catch (err) {
    alert("Error connecting to server.");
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