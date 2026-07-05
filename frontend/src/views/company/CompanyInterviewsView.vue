<template>
  <div>
    <h2 class="mb-4">Scheduled Interviews</h2>

    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else-if="interviews.length === 0" class="alert alert-info">
      You have no interviews scheduled at the moment.
    </div>

    <div v-else class="card shadow-sm border-0">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-dark">
            <tr>
              <th>Date & Time</th>
              <th>Applicant</th>
              <th>Role & Round</th>
              <th>Location / Link</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="inv in interviews" :key="inv.id">
              <td>
                <strong>{{ new Date(inv.interview_date).toLocaleDateString() }}</strong><br>
                <small class="text-muted">{{ inv.interview_time }}</small>
              </td>
              <td><span class="fw-bold text-primary">{{ inv.student_name }}</span></td>
              <td>
                {{ inv.job_title }}<br>
                <span class="badge bg-secondary">Round {{ inv.interview_round }}</span>
              </td>
              <td>
                <span v-if="inv.interview_mode === 'online'">
                  <a :href="inv.meeting_link_or_venue" target="_blank"><i class="fas fa-video me-1"></i> Meeting Link</a>
                </span>
                <span v-else><i class="fas fa-map-pin me-1"></i> {{ inv.meeting_link_or_venue }}</span>
              </td>
              <td>
                <span :class="getStatusBadgeClass(inv.status)">{{ inv.status.toUpperCase() }}</span>
              </td>
              <td>
                <button class="btn btn-sm btn-outline-info" @click="openEditModal(inv)">
                  <i class="fas fa-edit"></i> Edit
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="editingInterview" class="modal-backdrop fade show"></div>
    <div v-if="editingInterview" class="modal fade show d-block" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-info text-dark">
            <h5 class="modal-title">Edit Interview</h5>
            <button type="button" class="btn-close" @click="closeEditModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitEdit">
              
              <div class="mb-3">
                <label class="form-label">Interview Status</label>
                <select class="form-select font-weight-bold" v-model="formData.status" required>
                  <option value="scheduled">Scheduled (Upcoming)</option>
                  <option value="completed">Completed</option>
                  <option value="cancelled">Cancelled</option>
                </select>
              </div>

              <div class="mb-3">
                <label class="form-label">Mode</label>
                <select class="form-select" v-model="formData.interview_mode" required>
                  <option value="online">Online (Video Call)</option>
                  <option value="in-person">In-Person (Campus/Office)</option>
                </select>
              </div>
              
              <div class="row mb-3">
                <div class="col-6">
                  <label class="form-label">Date</label>
                  <input type="date" class="form-control" v-model="formData.interview_date" required>
                </div>
                <div class="col-6">
                  <label class="form-label">Time</label>
                  <input type="time" class="form-control" v-model="formData.interview_time" required>
                </div>
              </div>
              
              <div class="mb-4">
                <label class="form-label">Meeting Link or Venue Details</label>
                <textarea class="form-control" rows="2" v-model="formData.meeting_link_or_venue" required></textarea>
              </div>
              
              <button type="submit" class="btn btn-info w-100" :disabled="isSubmitting">
                {{ isSubmitting ? 'Saving...' : 'Update Interview' }}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const interviews = ref([]);
const loading = ref(true);

const editingInterview = ref(null);
const isSubmitting = ref(false);
const formData = ref({});

onMounted(fetchInterviews);

async function fetchInterviews() {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/company/interviews", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      interviews.value = await response.json();
    }
  } catch (err) {
    console.error("Failed to load interviews", err);
  } finally {
    loading.value = false;
  }
}

function getStatusBadgeClass(status) {
  const map = {
    'scheduled': 'badge bg-primary',
    'completed': 'badge bg-success',
    'cancelled': 'badge bg-danger'
  };
  return map[status] || 'badge bg-secondary';
}

function openEditModal(inv) {
  // Deep copy so we don't accidentally update the UI before saving
  formData.value = { ...inv }; 
  editingInterview.value = inv;
}

function closeEditModal() {
  editingInterview.value = null;
  formData.value = {};
}

async function submitEdit() {
  isSubmitting.value = true;
  const token = sessionStorage.getItem('token');
  
  try {
    const response = await fetch(`http://localhost:5000/api/interviews/${editingInterview.value.id}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        "Authentication-Token": token
      },
      body: JSON.stringify(formData.value)
    });
    
    if (response.ok) {
      alert("Interview updated successfully!");
      fetchInterviews(); // Refresh the list
      closeEditModal();
    } else {
      const data = await response.json();
      alert(`Failed: ${data.message}`);
    }
  } catch (err) {
    alert("Error connecting to server.");
  } finally {
    isSubmitting.value = false;
  }
}
</script>