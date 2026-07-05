<template>
  <div class="d-flex justify-content-between align-items-center mb-4">
      <h2>Manage Companies</h2>
      <input type="text" class="form-control w-25" placeholder="Search by name or industry..." v-model="searchQuery">
    
    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else class="card shadow-sm">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-dark">
            <tr>
              <th>Company ID</th>
              <th>Name</th>
              <th>Industry</th>
              <th>HR Contact</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="company in filteredCompanies" :key="company.id">
              <td>{{ company.id }}</td>
              <td>
                <a href="#" class="text-info text-decoration-none fw-bold" @click.prevent="openCompanyModal(company.id)">
                  {{ company.company_name }}
                </a>
              </td>
              <td>{{ company.industry || '-' }}</td>
              <td>
                <div>{{ company.hr_contact_name || '-' }}</div>
                <div class="small text-muted">{{ company.hr_contact_email || '-' }}</div>
              </td>
              <td>
                <span :class="getStatusBadgeClass(company.approval_status)">
                  {{ (company.approval_status || 'PENDING').toUpperCase() }}
                </span>
              </td>
              <td>
                <select 
                  class="form-select form-select-sm" 
                  style="width: 130px; display: inline-block; margin-right: 5px;"
                  v-model="company.newStatus"
                >
                  <option value="pending">Pending</option>
                  <option value="approved">Approved</option>
                  <option value="rejected">Rejected</option>
                  <option value="blacklisted">Blacklisted</option>
                </select>
                <button class="btn btn-sm btn-primary" @click="updateCompanyStatus(company)">Update</button>
              </td>
            </tr>
          </tbody>
        </table>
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
import { ref, computed, onMounted } from 'vue';

const companies = ref([]);
const loading = ref(true);

// Modal State
const activeCompany = ref(null);

onMounted(async () => {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/company/profile", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      const data = await response.json();
      companies.value = data.map(c => ({ ...c, newStatus: c.approval_status || 'pending' }));
    }
  } catch (err) {
    console.error("Failed to load companies", err);
  } finally {
    loading.value = false;
  }
});

// OPEN MODAL FUNCTION
async function openCompanyModal(companyId) {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch(`http://localhost:5000/api/company/${companyId}`, { 
      headers: { "Authentication-Token": token } 
    });
    if (response.ok) {
      activeCompany.value = await response.json();
    }
  } catch (err) {
    console.error("Failed to load company profile", err);
  }
}

function getStatusBadgeClass(status) {
  const map = {
    'pending': 'badge bg-warning text-dark',
    'approved': 'badge bg-success',
    'rejected': 'badge bg-danger',
    'blacklisted': 'badge bg-dark'
  };
  return map[status] || 'badge bg-warning text-dark';
}

async function updateCompanyStatus(company) {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch(`http://localhost:5000/api/admin/companies/${company.id}/status`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        "Authentication-Token": token
      },
      body: JSON.stringify({ approval_status: company.newStatus })
    });
    
    if (response.ok) {
      company.approval_status = company.newStatus;
      alert("Company status updated.");
    } else {
      const data = await response.json();
      alert(`Failed: ${data.message}`);
    }
  } catch (err) {
    alert("Error connecting to server.");
  }
}


const searchQuery = ref('');

const filteredCompanies = computed(() => {
  if (!searchQuery.value) return companies.value;
  const lowerCaseQuery = searchQuery.value.toLowerCase();
  return companies.value.filter(c => {
    const name = c.company_name.toLowerCase();
    const industry = (c.industry || '').toLowerCase();
    return name.includes(lowerCaseQuery) || industry.includes(lowerCaseQuery);
  });
});

</script>