<template>
  <div>
    <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-center mb-4 gap-3">
      <h2>Available Placement Drives</h2>
      
      <div class="d-flex gap-3">
        <div class="form-check form-switch d-flex align-items-center">
          <input class="form-check-input me-2" type="checkbox" id="eligibleFilter" v-model="showOnlyEligible">
          <label class="form-check-label text-nowrap" for="eligibleFilter">Eligible Only</label>
        </div>
        <input type="text" class="form-control" placeholder="Search role or company..." v-model="searchQuery">
      </div>
    </div>
    
    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else-if="error" class="alert alert-danger">{{ error }}</div>
    
    <div v-else-if="filteredDrives.length === 0" class="alert alert-info">
      No placement drives match your criteria right now. Check back later!
    </div>

    <div v-else class="row g-4">
      <div class="col-md-6 col-lg-4" v-for="drive in filteredDrives" :key="drive.id">
        <div class="card h-100 shadow-sm border">
          <div class="card-body">
            <h5 class="card-title text-primary">{{ drive.job_title }}</h5>
            <h6 class="card-subtitle mb-3">
              <a href="#" class="text-decoration-none text-info fw-bold" @click.prevent="openCompanyModal(drive.company_id)">
                 <i class="fas fa-building me-1"></i> {{ drive.company_name }}
              </a>
            </h6>
            <p class="card-text text-truncate">{{ drive.job_description }}</p>
            
            <ul class="list-unstyled mb-3 small">
              <li class="mb-1"><i class="fas fa-map-marker-alt text-secondary me-2"></i><strong>Location:</strong> {{ drive.job_location || 'Not specified' }}</li>
              <li class="mb-1"><i class="fas fa-rupee-sign text-secondary me-2"></i><strong>Package:</strong> {{ drive.salary_package }} {{ drive.package_currency }}</li>
              <li class="mb-1"><i class="fas fa-graduation-cap text-secondary me-2"></i><strong>Min CGPA:</strong> {{ drive.eligibility_cgpa || 'N/A' }}</li>
              <li><i class="fas fa-clock text-secondary me-2"></i><strong>Deadline:</strong> {{ new Date(drive.application_deadline).toLocaleDateString() }}</li>
            </ul>
          </div>
          <div class="card-footer bg-white border-top-0 pt-0">
            <button 
              class="btn w-100" 
              :class="appliedDriveIds.includes(drive.id) ? 'btn-secondary' : 'btn-success'"
              :disabled="appliedDriveIds.includes(drive.id)"
              @click="applyForDrive(drive.id)"
            >
              <i v-if="appliedDriveIds.includes(drive.id)" class="fas fa-check-circle me-1"></i>
              {{ appliedDriveIds.includes(drive.id) ? 'Applied' : 'Apply Now' }}
            </button>
          </div>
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

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';

const drives = ref([]);
const appliedDriveIds = ref([]);
const loading = ref(true);
const error = ref(null);
const searchQuery = ref('');
const showOnlyEligible = ref(false);
const studentProfile = ref({});
const activeCompany = ref(null);

onMounted(async () => {
  await Promise.all([fetchDrives(), fetchApplications(), fetchMyProfile()]);
  loading.value = false;
});

async function fetchMyProfile() {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/student/profile", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) studentProfile.value = await response.json();
  } catch (err) { console.error(err); }
}

async function fetchDrives() {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/drives", {
      headers: { "Authentication-Token": token }
    });
    const data = await response.json();
    
    if (!response.ok) {
      error.value = data.message || "Failed to fetch drives.";
    } else {
      drives.value = data;
    }
  } catch (err) {
    error.value = "Cannot connect to server.";
  }
}

async function fetchApplications() {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/applications", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      const data = await response.json();
      appliedDriveIds.value = data.map(app => app.drive_id);
    }
  } catch (err) {
    console.error("Failed to load application history", err);
  }
}

const filteredDrives = computed(() => {
  let result = drives.value;

  if (searchQuery.value) {
    const sq = searchQuery.value.toLowerCase();
    result = result.filter(d => 
      (d.job_title && d.job_title.toLowerCase().includes(sq)) || 
      (d.company_name && d.company_name.toLowerCase().includes(sq))
    );
  }

  if (showOnlyEligible.value) {
    const myCgpa = studentProfile.value.cgpa || 0;
    const myBranch = (studentProfile.value.branch || '').toLowerCase();
    
    result = result.filter(d => {
      const meetsCgpa = !d.eligibility_cgpa || myCgpa >= d.eligibility_cgpa;
      const reqBranches = (d.eligibility_branch || '').toLowerCase();
      const meetsBranch = !reqBranches || reqBranches.includes(myBranch);
      return meetsCgpa && meetsBranch;
    });
  }

  return result;
});

async function applyForDrive(driveId) {
  if (!confirm("Are you sure you want to apply for this role?")) return;
  
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/applications", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authentication-Token": token
      },
      body: JSON.stringify({ drive_id: driveId })
    });
    
    const data = await response.json();
    
    if (response.ok) {
      alert("Application submitted successfully!");
      appliedDriveIds.value.push(driveId);
    } else {
      alert(`Application Failed: ${data.message}`);
    }
  } catch (err) {
    alert("An error occurred while submitting your application.");
  }
}

async function openCompanyModal(companyId) {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch(`http://localhost:5000/api/company/${companyId}`, { 
      headers: { "Authentication-Token": token } 
    });
    if (response.ok) activeCompany.value = await response.json();
  } catch (err) {
    console.error("Failed to load company details", err);
  }
}
</script>