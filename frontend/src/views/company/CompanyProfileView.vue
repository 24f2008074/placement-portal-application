<template>
  <div class="row justify-content-center">
    <div class="col-md-8 mt-3">
      <div class="card shadow-sm">
        <div class="card-header bg-dark text-white">
          <h4 class="mb-0">Company Profile</h4>
        </div>
        <div class="card-body">
          <form @submit.prevent="saveProfile">
            <div class="row mb-3">
              <div class="col-md-6">
                <label class="form-label">Company Name</label>
                <input type="text" class="form-control" v-model="profile.company_name" required>
              </div>
              <div class="col-md-6">
                <label class="form-label">Industry</label>
                <input type="text" class="form-control" v-model="profile.industry">
              </div>
            </div>

            <h5 class="mt-4 mb-3 text-muted border-bottom pb-2">HR Contact Details</h5>
            <div class="row mb-3">
              <div class="col-md-4">
                <label class="form-label">Contact Name</label>
                <input type="text" class="form-control" v-model="profile.hr_contact_name">
              </div>
              <div class="col-md-4">
                <label class="form-label">Email Address</label>
                <input type="email" class="form-control" v-model="profile.hr_contact_email">
              </div>
              <div class="col-md-4">
                <label class="form-label">Phone Number</label>
                <input type="text" class="form-control" v-model="profile.hr_contact_phone">
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label">Website URL</label>
              <input type="url" class="form-control" v-model="profile.website" placeholder="https://...">
            </div>

            <div class="mb-4">
              <label class="form-label">Company Description</label>
              <textarea class="form-control" rows="4" v-model="profile.company_description"></textarea>
            </div>

            <div v-if="apiMessage" :class="['alert py-2', isError ? 'alert-danger' : 'alert-success']">
              {{ apiMessage }}
            </div>

            <button type="submit" class="btn btn-primary w-100">Save Company Profile</button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const profile = ref({
  company_name: '', industry: '', hr_contact_name: '',
  hr_contact_email: '', hr_contact_phone: '', website: '',
  company_description: ''
});

const apiMessage = ref('');
const isError = ref(false);

onMounted(async () => {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/company/profile", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      const data = await response.json();
      if (data.company_name) profile.value = data;
    }
  } catch (err) {
    console.error("Failed to load profile", err);
  }
});

async function saveProfile() {
  apiMessage.value = '';
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/company/profile", {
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