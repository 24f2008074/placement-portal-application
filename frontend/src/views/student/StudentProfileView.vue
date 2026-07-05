<template>
  <div class="row justify-content-center">
    <div class="col-md-8 mt-3">
      <div class="card shadow-sm">
        <div class="card-header bg-primary text-white">
          <h4 class="mb-0">My Academic Profile</h4>
        </div>
        <div class="card-body">
          <form @submit.prevent="saveProfile">
            <div class="row mb-3">
              <div class="col-md-6">
                <label class="form-label">First Name</label>
                <input type="text" class="form-control" v-model="profile.first_name" required>
              </div>
              <div class="col-md-6">
                <label class="form-label">Last Name</label>
                <input type="text" class="form-control" v-model="profile.last_name" required>
              </div>
            </div>

            <div class="row mb-3">
              <div class="col-md-6">
                <label class="form-label">Roll Number</label>
                <input type="text" class="form-control" v-model="profile.roll_number" required>
              </div>
              <div class="col-md-6">
                <label class="form-label">Date of Birth</label>
                <input type="date" class="form-control" v-model="profile.date_of_birth">
              </div>
            </div>

            <div class="row mb-3">
              <div class="col-md-4">
                <label class="form-label">Branch</label>
                <select class="form-select" v-model="profile.branch">
                  <option value="">Select Branch...</option>
                  <option value="Computer Science">Computer Science</option>
                  <option value="Information Technology">Information Technology</option>
                  <option value="Electronics">Electronics</option>
                  <option value="Mechanical">Mechanical</option>
                </select>
              </div>
              <div class="col-md-4">
                <label class="form-label">CGPA</label>
                <input type="number" step="0.01" min="0" max="10" class="form-control" v-model="profile.cgpa">
              </div>
              <div class="col-md-4">
                <label class="form-label">Passing Year</label>
                <input type="number" class="form-control" v-model="profile.passing_year">
              </div>
            </div>

            <div class="mb-4">
              <label class="form-label">Resume URL (Google Drive / GitHub Link)</label>
              <input type="url" class="form-control" v-model="profile.resume_url" placeholder="https://...">
            </div>

            <div v-if="apiMessage" :class="['alert py-2', isError ? 'alert-danger' : 'alert-success']">
              {{ apiMessage }}
            </div>

            <button type="submit" class="btn btn-primary w-100">Save Profile</button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const profile = ref({
  first_name: '',
  last_name: '',
  roll_number: '',
  date_of_birth: '',
  branch: '',
  cgpa: null,
  passing_year: null,
  resume_url: ''
});

const apiMessage = ref('');
const isError = ref(false);

onMounted(async () => {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/student/profile", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      const data = await response.json();
      // Populate form if data exists
      if (data.first_name) {
          profile.value = data;
          // Format date for the HTML date input if it exists
          if (profile.value.date_of_birth) {
              profile.value.date_of_birth = profile.value.date_of_birth.split('T')[0];
          }
      }
    }
  } catch (err) {
    console.error("Failed to load profile", err);
  }
});

async function saveProfile() {
  apiMessage.value = '';
  const token = sessionStorage.getItem('token');
  
  try {
    const response = await fetch("http://localhost:5000/api/student/profile", {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        "Authentication-Token": token
      },
      body: JSON.stringify(profile.value)
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      isError.value = true;
      apiMessage.value = data.message || "Failed to update profile.";
    } else {
      isError.value = false;
      apiMessage.value = "Profile updated successfully!";
    }
  } catch (err) {
    isError.value = true;
    apiMessage.value = "Cannot connect to server.";
  }
}
</script>