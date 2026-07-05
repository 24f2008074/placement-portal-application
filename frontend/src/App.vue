<template>
  <div class="container-fluid p-0">
    <nav class="navbar navbar-expand-lg bg-dark" data-bs-theme="dark">
      <div class="container-fluid">
        <RouterLink class="navbar-brand" to="/">Placement Portal</RouterLink>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav me-auto mb-2 mb-lg-0">
            <li class="nav-item" v-if="!isLoggedIn">
              <RouterLink class="nav-link" to="/login">Login</RouterLink>
            </li>
            <li class="nav-item" v-if="!isLoggedIn">
              <RouterLink class="nav-link" to="/register">Register</RouterLink>
            </li>

            <template v-if="isLoggedIn && userRole === 'student'">
              <li class="nav-item"><RouterLink class="nav-link" to="/student/dashboard">Job Board</RouterLink></li>
              <li class="nav-item"><RouterLink class="nav-link" to="/student/history">My Applications</RouterLink></li>
              <li class="nav-item"><RouterLink class="nav-link" to="/student/profile">My Profile</RouterLink></li>
            </template>

            <template v-if="isLoggedIn && userRole === 'company'">
              <li class="nav-item"><RouterLink class="nav-link" to="/company/dashboard">Dashboard</RouterLink></li>
              <li class="nav-item"><RouterLink class="nav-link" to="/company/drives">Manage Drives</RouterLink></li>
              <li class="nav-item"><RouterLink class="nav-link" to="/company/profile">Company Profile</RouterLink></li>
              <li class="nav-item"><RouterLink class="nav-link" to="/company/interviews">Interviews</RouterLink></li>
            </template>

            <template v-if="isLoggedIn && userRole === 'admin'">
              <li class="nav-item"><RouterLink class="nav-link" to="/admin/dashboard">Dashboard</RouterLink></li>
              <li class="nav-item"><RouterLink class="nav-link" to="/admin/companies">Manage Companies</RouterLink></li>
              <li class="nav-item"><RouterLink class="nav-link" to="/admin/students">Manage Students</RouterLink></li>
              <li class="nav-item"><RouterLink class="nav-link" to="/admin/drives">Manage Drives</RouterLink></li>
              <li class="nav-item"><RouterLink class="nav-link" to="/admin/applications">Manage Applications</RouterLink></li>
            </template>
          </ul>

          <div class="d-flex" v-if="isLoggedIn">
            <span class="navbar-text me-3 text-light">Logged in as: {{ userRole }}</span>
            <button class="btn btn-outline-danger btn-sm" @click="logout">Logout</button>
          </div>
        </div>
      </div>
    </nav>

    <div class="container mt-4">
      <RouterView />
    </div>
  </div>
</template>

<script setup>
import { ref, watchEffect } from 'vue';
import { useRouter, useRoute } from 'vue-router';

const router = useRouter();
const route = useRoute();

const isLoggedIn = ref(false);
const userRole = ref('');

// Watch route changes to dynamically update the navbar if sessionStorage changes
watchEffect(() => {
  // Trigger dependency on route path so it re-evaluates on navigation
  route.path; 
  const token = sessionStorage.getItem('token');
  const role = sessionStorage.getItem('role');
  
  if (token && role) {
    isLoggedIn.value = true;
    userRole.value = role;
  } else {
    isLoggedIn.value = false;
    userRole.value = '';
  }
});

async function logout() {
  const token = sessionStorage.getItem('token');
  if (token) {
    try {
      await fetch("http://localhost:5000/api/logout", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authentication-Token": token // Flask-Security requires this header
        }
      });
    } catch (e) {
      console.error("Logout API failed, clearing local storage anyway.", e);
    }
  }
  
  sessionStorage.removeItem('token');
  sessionStorage.removeItem('role');
  isLoggedIn.value = false;
  router.push('/login');
}
</script>