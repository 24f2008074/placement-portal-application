<template>
  <div>
    <h2 class="mb-4">Company Dashboard</h2>

    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else>
      <div v-if="company.approval_status === 'pending'" class="alert alert-warning shadow-sm">
        <h4 class="alert-heading"><i class="fas fa-clock"></i> Account Pending Approval</h4>
        <p>Your company registration is currently under review by the Institute Admin. You can update your profile, but you will not be able to post placement drives until you are approved.</p>
      </div>

      <div v-if="company.approval_status === 'blacklisted'" class="alert alert-danger shadow-sm">
        <h4 class="alert-heading"><i class="fas fa-ban"></i> Account Suspended</h4>
        <p>Your account has been blacklisted by the administration. Please contact the placement cell for more information.</p>
      </div>

      <div class="row g-4 mt-1">
        <div class="col-md-4">
          <div class="card shadow-sm h-100 border-primary border-top border-4">
            <div class="card-body">
              <h4 class="card-title text-primary">{{ company.company_name || 'Setup Pending' }}</h4>
              <p class="text-muted mb-4">{{ company.industry || 'Industry not specified' }}</p>
              
              <h6>HR Contact</h6>
              <p class="mb-1"><i class="fas fa-user text-secondary me-2"></i>{{ company.hr_contact_name || 'N/A' }}</p>
              <p class="mb-1"><i class="fas fa-envelope text-secondary me-2"></i>{{ company.hr_contact_email || 'N/A' }}</p>
              
              <hr>
              <router-link to="/company/profile" class="btn btn-outline-primary btn-sm w-100">Edit Profile</router-link>
            </div>
          </div>
        </div>

        <div class="col-md-8">
          <div class="card shadow-sm h-100">
            <div class="card-header bg-white d-flex justify-content-between align-items-center">
              <h5 class="mb-0">Active Placement Drives</h5>
              <router-link to="/company/drives" class="btn btn-sm btn-success">Manage Drives</router-link>
            </div>
            <div class="card-body p-0">
              <div v-if="drives.length === 0" class="p-4 text-center text-muted">
                No placement drives created yet.
              </div>
              <ul class="list-group list-group-flush" v-else>
                <li class="list-group-item p-3 d-flex justify-content-between align-items-center" v-for="drive in drives" :key="drive.id">
                  <div>
                    <h6 class="mb-1">{{ drive.job_title }}</h6>
                    <small class="text-muted">Status: <span class="fw-bold">{{ drive.status.toUpperCase() }}</span></small>
                  </div>
                  <div class="text-end">
                    <span class="badge bg-primary rounded-pill fs-6 px-3 py-2">
                      {{ drive.applicant_count || 0 }} Applicants
                    </span>
                  </div>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const company = ref({});
const drives = ref([]);
const loading = ref(true);

onMounted(async () => {
  const token = sessionStorage.getItem('token');
  try {
    // Fetch Profile
    const profileRes = await fetch("http://localhost:5000/api/company/profile", { 
      headers: { "Authentication-Token": token }
    });
    if (profileRes.ok) company.value = await profileRes.json();

    // Fetch Drives for stats
    const drivesRes = await fetch("http://localhost:5000/api/drives", { 
      headers: { "Authentication-Token": token }
    });
    if (drivesRes.ok) drives.value = await drivesRes.json();
    
  } catch (err) {
    console.error("Failed to fetch dashboard data", err);
  } finally {
    loading.value = false;
  }
});
</script>