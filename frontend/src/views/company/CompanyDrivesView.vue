<template>
  <div>
    <h2 class="mb-4">Manage Placement Drives</h2>

    <div v-if="companyStatus !== 'approved'" class="alert alert-warning shadow-sm mb-4">
      <i class="fas fa-lock me-2"></i> 
      <strong>Form Locked:</strong> You cannot post new placement drives until your company profile is approved by the Admin.
    </div>

    <div v-else class="card shadow-sm mb-5 border-primary">
      <div class="card-header bg-primary text-white">
        <h5 class="mb-0">Post a New Drive</h5>
      </div>
      <div class="card-body">
        <form @submit.prevent="createDrive">
          <div class="row mb-3">
            <div class="col-md-6">
              <label class="form-label">Drive Name (e.g., Summer 2026 Hiring)</label>
              <input type="text" class="form-control" v-model="newDrive.drive_name" required>
            </div>
            <div class="col-md-6">
              <label class="form-label">Job Title</label>
              <input type="text" class="form-control" v-model="newDrive.job_title" required>
            </div>
          </div>

          <div class="mb-3">
            <label class="form-label">Job Description</label>
            <textarea class="form-control" rows="3" v-model="newDrive.job_description" required></textarea>
          </div>

          <div class="row mb-3">
            <div class="col-md-3">
              <label class="form-label">Salary Package</label>
              <input type="number" class="form-control" v-model="newDrive.salary_package" required>
            </div>
            <div class="col-md-2">
              <label class="form-label">Currency</label>
              <input type="text" class="form-control" placeholder="INR" v-model="newDrive.package_currency" required>
            </div>
            <div class="col-md-7">
              <label class="form-label">Location</label>
              <input type="text" class="form-control" v-model="newDrive.job_location" required>
            </div>
          </div>

          <div class="row mb-4">
            <div class="col-md-4">
              <label class="form-label">Eligible Branches (Comma separated)</label>
              <input type="text" class="form-control" v-model="newDrive.eligibility_branch">
            </div>
            <div class="col-md-2">
              <label class="form-label">Min CGPA</label>
              <input type="number" step="0.1" class="form-control" v-model="newDrive.eligibility_cgpa">
            </div>
            <div class="col-md-3">
              <label class="form-label">Drive Date</label>
              <input type="datetime-local" class="form-control" v-model="newDrive.date_of_drive">
            </div>
            <div class="col-md-3">
              <label class="form-label">App Deadline</label>
              <input type="datetime-local" class="form-control" v-model="newDrive.application_deadline">
            </div>
          </div>

          <button type="submit" class="btn btn-primary" :disabled="isSubmitting">
            {{ isSubmitting ? 'Posting...' : 'Create Drive' }}
          </button>
        </form>
      </div>
    </div>

    <h4>My Posted Drives</h4>
    <div v-if="drives.length === 0" class="alert alert-secondary">
      You haven't posted any drives yet.
    </div>
    
    <div class="row g-4 mt-1">
      <div class="col-md-6 col-lg-4" v-for="drive in drives" :key="drive.id">
        <div class="card h-100 shadow-sm">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-2">
              <h5 class="card-title text-primary mb-0">{{ drive.job_title }}</h5>
              <span :class="drive.status === 'upcoming' ? 'badge bg-warning text-dark' : 'badge bg-secondary'">
                {{ drive.status.toUpperCase() }}
              </span>
            </div>
            <h6 class="card-subtitle text-muted mb-3">{{ drive.drive_name }}</h6>
            <p class="card-text small text-truncate">{{ drive.job_description }}</p>
          </div>
          <div class="card-footer bg-white">
            <RouterLink :to="`/company/drives/${drive.id}/applicants`" class="btn btn-outline-primary btn-sm w-100">
              View Applicants
            </RouterLink>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const drives = ref([]);
const isSubmitting = ref(false);
const companyStatus = ref('pending'); // Default to pending to lock form initially

const newDrive = ref({
  drive_name: '', job_title: '', job_description: '',
  package_currency: 'INR', salary_package: null, job_location: '',
  eligibility_branch: '', eligibility_cgpa: null,
  date_of_drive: '', application_deadline: ''
});

onMounted(async () => {
  await fetchProfileStatus();
  await fetchDrives();
});

// NEW FUNCTION: Fetch the company profile to check their status
async function fetchProfileStatus() {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/company/profile", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      const data = await response.json();
      if (data.approval_status) {
        companyStatus.value = data.approval_status;
      }
    }
  } catch (err) {
    console.error("Failed to load profile status", err);
  }
}

async function fetchDrives() {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/drives", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      drives.value = await response.json();
    }
  } catch (err) {
    console.error("Failed to load drives", err);
  }
}

async function createDrive() {
  isSubmitting.value = true;
  const token = sessionStorage.getItem('token');
  
  try {
    const response = await fetch("http://localhost:5000/api/drives", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authentication-Token": token
      },
      body: JSON.stringify(newDrive.value)
    });
    
    const data = await response.json();
    
    if (response.ok) {
      alert("Drive created successfully! Note: It must be approved by an Admin before students can see it.");
      fetchDrives(); // Refresh the list
      // Reset form
      newDrive.value = {
        drive_name: '', job_title: '', job_description: '',
        package_currency: 'INR', salary_package: null, job_location: '',
        eligibility_branch: '', eligibility_cgpa: null,
        date_of_drive: '', application_deadline: ''
      };
    } else {
      alert(`Failed: ${data.message}`);
    }
  } catch (err) {
    alert("Cannot connect to server.");
  } finally {
    isSubmitting.value = false;
  }
}
</script>