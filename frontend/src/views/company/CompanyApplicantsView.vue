<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2>Applicants for Drive #{{ driveId }}</h2>
      <button class="btn btn-outline-secondary" @click="$router.push('/company/drives')">Back to Drives</button>
    </div>

    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else-if="applicants.length === 0" class="alert alert-info">
      No students have applied to this drive yet.
    </div>

    <div v-else class="card shadow-sm">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-dark">
            <tr>
              <th>Applicant</th> 
              <th>Applied On</th>
              <th>Current Status</th>
              <th>HR Remark</th>
              <th>Update Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in applicants" :key="app.id">
              <td>
                <a href="#" class="text-primary text-decoration-none fw-bold" @click.prevent="openStudentModal(app.student_id)">
                  {{ app.student_name }}
                </a><br>
                <small class="text-muted">{{ app.student_roll }}</small>
              </td>
              <td>{{ new Date(app.applied_on).toLocaleDateString() }}</td>

              <td>
                <span :class="getStatusBadgeClass(app.status)">{{ app.status.toUpperCase() }}</span>
              </td>
              <td>
                <input type="text" class="form-control form-control-sm" v-model="app.remark" placeholder="Add remark...">
              </td>
              <td>
                <div class="input-group input-group-sm mb-1">
                  <select class="form-select" v-model="app.newStatus">
                    <option value="applied">Applied</option>
                    <option value="shortlisted">Shortlisted</option>
                    <option value="waiting">Waiting</option>
                    <option value="selected">Selected</option>
                    <option value="rejected">Rejected</option>
                  </select>
                  <button class="btn btn-primary" @click="updateStatus(app)">Save</button>
                </div>

                <div v-if="['shortlisted', 'waiting'].includes(app.status)">
                  <button v-if="!app.interview_date" class="btn btn-outline-info btn-sm w-100 mt-1" @click="openInterviewModal(app)">
                    <i class="fas fa-calendar-plus me-1"></i> Schedule Interview
                  </button>
                  <button v-else class="btn btn-outline-secondary btn-sm w-100 mt-1" @click="$router.push('/company/interviews')">
                    <i class="fas fa-calendar-check me-1"></i> Manage Interview
                  </button>
                </div>

                <div v-if="app.status === 'selected'">
                  <button class="btn btn-outline-success btn-sm w-100 mt-1" @click="openOfferModal(app)">
                    <i class="fas fa-file-contract me-1"></i> Generate Offer
                  </button>
                </div>
              </td>

              

            </tr>
          </tbody>
        </table>
      </div>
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
    <div v-if="activeAppForInterview" class="modal-backdrop fade show"></div>
    <div v-if="activeAppForInterview" class="modal fade show d-block" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-info text-dark">
            <h5 class="modal-title">Schedule Interview for {{ activeAppForInterview.student_name }}</h5>
            <button type="button" class="btn-close" @click="closeInterviewModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitInterview">
              <div class="mb-3">
                <label class="form-label">Interview Round</label>
                <input type="number" class="form-control" v-model="interviewData.interview_round" required min="1">
              </div>
              <div class="mb-3">
                <label class="form-label">Mode</label>
                <select class="form-select" v-model="interviewData.interview_mode" required>
                  <option value="online">Online (Video Call)</option>
                  <option value="in-person">In-Person (Campus/Office)</option>
                </select>
              </div>
              <div class="row mb-3">
                <div class="col-6">
                  <label class="form-label">Date</label>
                  <input type="date" class="form-control" v-model="interviewData.interview_date" required>
                </div>
                <div class="col-6">
                  <label class="form-label">Time</label>
                  <input type="time" class="form-control" v-model="interviewData.interview_time" required>
                </div>
              </div>
              <div class="mb-4">
                <label class="form-label">Meeting Link or Venue Details</label>
                <textarea class="form-control" rows="2" v-model="interviewData.meeting_link_or_venue" required></textarea>
              </div>
              <button type="submit" class="btn btn-info w-100" :disabled="isScheduling">
                {{ isScheduling ? 'Scheduling...' : 'Send Interview Invite' }}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
    <div v-if="activeAppForOffer" class="modal-backdrop fade show"></div>
    <div v-if="activeAppForOffer" class="modal fade show d-block" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content border-success">
          <div class="modal-header bg-success text-white">
            <h5 class="modal-title"><i class="fas fa-file-contract me-2"></i>Generate Offer Letter</h5>
            <button type="button" class="btn-close btn-close-white" @click="closeOfferModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitOffer">
              <p>Generate an official offer for <strong>{{ activeAppForOffer.student_name }}</strong>.</p>
              
              <div class="mb-3">
                <label class="form-label">Base Salary Package</label>
                <div class="input-group">
                  <span class="input-group-text">₹</span>
                  <input type="number" class="form-control" v-model="offerData.base_salary" required placeholder="e.g. 1200000">
                </div>
              </div>
              
              <div class="mb-4">
                <label class="form-label">Expected Joining Date</label>
                <input type="date" class="form-control" v-model="offerData.joining_date" required>
              </div>
              
              <button type="submit" class="btn btn-success w-100" :disabled="isGenerating">
                {{ isGenerating ? 'Generating...' : 'Issue Offer Letter' }}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';

const route = useRoute();
const driveId = route.params.driveId; // Assumes your router is setup as /company/drives/:driveId/applicants

const applicants = ref([]);
const loading = ref(true);

onMounted(async () => {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch(`http://localhost:5000/api/drives/${driveId}/applications`, {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      const data = await response.json();
      // Add a local state variable for the dropdown selection
      applicants.value = data.map(app => ({ ...app, newStatus: app.status }));
    }
  } catch (err) {
    console.error("Failed to load applicants", err);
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

async function updateStatus(app) {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch(`http://localhost:5000/api/applications/${app.id}/status`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        "Authentication-Token": token
      },
      body: JSON.stringify({
        status: app.newStatus,
        remark: app.remark
      })
    });
    
    if (response.ok) {
      app.status = app.newStatus; // Update UI to reflect saved status
      alert("Status updated successfully.");
    } else {
      const data = await response.json();
      alert(`Failed: ${data.message}`);
    }
  } catch (err) {
    alert("Error connecting to server.");
  }
}

const activeStudent = ref(null);

async function openStudentModal(studentId) {
  const token = sessionStorage.getItem('token');
  const response = await fetch(`http://localhost:5000/api/student/${studentId}`, { 
    headers: { "Authentication-Token": token } 
  });
  if (response.ok) {
    activeStudent.value = await response.json();
  } else {
    alert("Could not load student profile.");
  }
}

const activeAppForInterview = ref(null);
const isScheduling = ref(false);
const interviewData = ref({
  interview_round: 1,
  interview_mode: 'online',
  interview_date: '',
  interview_time: '',
  meeting_link_or_venue: ''
});

function openInterviewModal(app) {
  activeAppForInterview.value = app;
}

function closeInterviewModal() {
  activeAppForInterview.value = null;
  interviewData.value = { interview_round: 1, interview_mode: 'online', interview_date: '', interview_time: '', meeting_link_or_venue: '' };
}

async function submitInterview() {
  isScheduling.value = true;
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch(`http://localhost:5000/api/applications/${activeAppForInterview.value.id}/interviews`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authentication-Token": token },
      body: JSON.stringify(interviewData.value)
    });
    
    if (response.ok) {
      alert("Interview scheduled successfully!");
      closeInterviewModal();
    } else {
      const data = await response.json();
      alert(`Failed: ${data.message}`);
    }
  } catch (err) {
    alert("Error scheduling interview.");
  } finally {
    isScheduling.value = false;
  }
}


// --- OFFER LETTER LOGIC ---
const activeAppForOffer = ref(null);
const isGenerating = ref(false);
const offerData = ref({
  base_salary: null,
  joining_date: ''
});

function openOfferModal(app) {
  activeAppForOffer.value = app;
}

function closeOfferModal() {
  activeAppForOffer.value = null;
  offerData.value = { base_salary: null, joining_date: '' };
}

async function submitOffer() {
  isGenerating.value = true;
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch(`http://localhost:5000/api/applications/${activeAppForOffer.value.id}/offer`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authentication-Token": token },
      body: JSON.stringify(offerData.value)
    });
    
    const data = await response.json();
    if (response.ok) {
      alert("Offer Letter successfully generated and sent to the student!");
      closeOfferModal();
    } else {
      alert(`Failed: ${data.message}`);
    }
  } catch (err) {
    alert("Error generating offer letter.");
  } finally {
    isGenerating.value = false;
  }
}

</script>