<template>
  <div>
    <h2 class="mb-4">Platform Applications Overview</h2>

    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else class="card shadow-sm">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-dark">
            <tr>
              <th>Date</th>
              <th>Student</th>
              <th>Company</th>
              <th>Job Title</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in applications" :key="app.id">
              <td>{{ new Date(app.applied_on).toLocaleDateString() }}</td>
              <td>
                <a href="#" class="text-primary text-decoration-none fw-bold" @click.prevent="openStudentModal(app.student_id)">
                  {{ app.student_name }}
                </a><br>
                <small class="text-muted">{{ app.student_roll }}</small>
              </td>
              <td>
                <a href="#" class="text-info text-decoration-none fw-bold" @click.prevent="openCompanyModal(app.company_id)">
                  {{ app.company_name }}
                </a>
              </td>
              <td>{{ app.job_title }}</td>
              <td>
                <span :class="getStatusBadgeClass(app.status)">{{ app.status.toUpperCase() }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="activeStudent" class="modal-backdrop fade show"></div>
    <div v-if="activeStudent" class="modal fade show d-block" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-primary text-white">
            <h5 class="modal-title">Student Profile</h5>
            <button type="button" class="btn-close btn-close-white" @click="activeStudent = null"></button>
          </div>
          <div class="modal-body">
            <p><strong>Name:</strong> {{ activeStudent.first_name }} {{ activeStudent.last_name }}</p>
            <p><strong>Roll No:</strong> {{ activeStudent.roll_number }}</p>
            <p><strong>Branch:</strong> {{ activeStudent.branch }}</p>
            <p><strong>CGPA:</strong> {{ activeStudent.cgpa }}</p>
            <p><strong>Passing Year:</strong> {{ activeStudent.passing_year }}</p>
            <a v-if="activeStudent.resume_url" :href="activeStudent.resume_url" target="_blank" class="btn btn-outline-primary btn-sm w-100 mt-2">View Resume</a>
            <p v-else class="text-muted text-center mt-3 mb-0">No resume uploaded</p>
          </div>
        </div>
      </div>
    </div>

    <div v-if="activeCompany" class="modal-backdrop fade show"></div>
    <div v-if="activeCompany" class="modal fade show d-block" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-info text-dark">
            <h5 class="modal-title">Company Profile</h5>
            <button type="button" class="btn-close" @click="activeCompany = null"></button>
          </div>
          <div class="modal-body">
            <h4 class="text-primary">{{ activeCompany.company_name }}</h4>
            <p><strong>Industry:</strong> {{ activeCompany.industry || 'N/A' }}</p>
            <p><strong>HR Contact:</strong> {{ activeCompany.hr_contact_name || 'N/A' }}</p>
            <p><strong>Email:</strong> <a :href="'mailto:'+activeCompany.hr_contact_email">{{ activeCompany.hr_contact_email }}</a></p>
            <hr>
            <p><strong>Description:</strong><br>{{ activeCompany.company_description || 'No description provided.' }}</p>
            <a v-if="activeCompany.website" :href="activeCompany.website" target="_blank" class="btn btn-outline-info btn-sm w-100 mt-2">Visit Website</a>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const applications = ref([]);
const loading = ref(true);

// Modal States
const activeStudent = ref(null);
const activeCompany = ref(null);

onMounted(async () => {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/applications", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) applications.value = await response.json();
  } catch (err) {
    console.error(err);
  } finally {
    loading.value = false;
  }
});

function getStatusBadgeClass(status) {
  const map = {
    'applied': 'badge bg-secondary', 'shortlisted': 'badge bg-info text-dark',
    'waiting': 'badge bg-warning text-dark', 'selected': 'badge bg-success',
    'rejected': 'badge bg-danger'
  };
  return map[status] || 'badge bg-secondary';
}

async function openStudentModal(studentId) {
  const token = sessionStorage.getItem('token');
  const response = await fetch(`http://localhost:5000/api/student/${studentId}`, { headers: { "Authentication-Token": token } });
  if (response.ok) activeStudent.value = await response.json();
}

async function openCompanyModal(companyId) {
  const token = sessionStorage.getItem('token');
  const response = await fetch(`http://localhost:5000/api/company/${companyId}`, { headers: { "Authentication-Token": token } });
  if (response.ok) activeCompany.value = await response.json();
}
</script>