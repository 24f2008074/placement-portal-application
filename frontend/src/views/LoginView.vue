<template>
  <div class="container-fluid mt-5">
    <div class="row justify-content-center">
      <div class="col-md-6 col-lg-4">
        <div class="card shadow-sm">
          <div class="card-body p-4">
            <h2 class="text-center mb-4">Login to Portal</h2>
            
            <form @submit.prevent="login">
              <div class="mb-3">
                <label for="loginEmail" class="form-label">Email address</label>
                <input type="email" class="form-control" id="loginEmail" v-model="email" required>
              </div>
              
              <div class="mb-3">
                <label for="loginPassword" class="form-label">Password</label>
                <input type="password" class="form-control" id="loginPassword" v-model="password" required>
                <div v-if="passwordError" class="form-text text-danger mt-1">{{ passwordError }}</div>
              </div>

              <div v-if="apiError" class="alert alert-danger py-2" role="alert">
                {{ apiError }}
              </div>

              <button type="submit" class="btn btn-primary w-100" :disabled="!isFormValid">
                Login
              </button>
            </form>
            
            <div class="text-center mt-3">
              <span>Don't have an account? </span>
              <router-link to="/register" class="text-decoration-none">Register here</router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

const email = ref('');
const password = ref('');
const apiError = ref('');

// Computed properties automatically update when their dependencies change
const isPasswordValid = computed(() => password.value.length >= 5);
const passwordError = computed(() => {
    if (password.value.length > 0 && !isPasswordValid.value) {
        return 'Password must be at least 5 characters long.';
    }
    return '';
});

const isFormValid = computed(() => email.value.length > 0 && isPasswordValid.value);

async function login() {
    apiError.value = ''; // Reset errors on new attempt

    try {
        const response = await fetch("http://localhost:5000/api/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                email: email.value,
                password: password.value,
            }),
        });

        const data = await response.json();

       if (!response.ok) {
            apiError.value = data.message || 'Login failed. Please try again.';
        } else {
            // Save token and role to sessionStorage cleanly
            sessionStorage.setItem('token', data.token);
            
            if (data.role) {
                sessionStorage.setItem('role', data.role); // <-- Reverted Pinia to sessionStorage
                
                // Strict routing based on explicit role
                if (data.role === 'admin') {
                    router.push('/admin/dashboard');
                } else if (data.role === 'company') {
                    router.push('/company/dashboard');
                } else if (data.role === 'student') {
                    router.push('/student/dashboard');
                } else {
                    apiError.value = `Unknown role received: ${data.role}`;
                }
            } else {
                console.error("Backend response:", data);
                apiError.value = "Login successful, but server did not return user role.";
            }
        }
    } catch (error) {
        console.error("Network error:", error);
        apiError.value = "Cannot connect to the server.";
    }
}
</script>