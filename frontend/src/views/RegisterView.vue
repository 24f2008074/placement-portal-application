<template>
  <div class="container-fluid mt-5">
    <div class="row justify-content-center">
      <div class="col-md-6 col-lg-5">
        <div class="card shadow-sm">
          <div class="card-body p-4">
            <h2 class="text-center mb-4">Create an Account</h2>
            
            <form @submit.prevent="register">
              
              <div class="mb-3">
                <label class="form-label d-block">I am registering as a:</label>
                <div class="form-check form-check-inline">
                  <input class="form-check-input" type="radio" id="roleStudent" value="student" v-model="role">
                  <label class="form-check-label" for="roleStudent">Student</label>
                </div>
                <div class="form-check form-check-inline">
                  <input class="form-check-input" type="radio" id="roleCompany" value="company" v-model="role">
                  <label class="form-check-label" for="roleCompany">Company</label>
                </div>
              </div>

              <div class="mb-3">
                <label for="regEmail" class="form-label">Email address</label>
                <input type="email" class="form-control" id="regEmail" v-model="email" required>
              </div>
              
              <div class="mb-3">
                <label for="regPassword" class="form-label">Password</label>
                <input type="password" class="form-control" id="regPassword" v-model="password" required>
                <div v-if="passwordError" class="form-text text-danger mt-1">{{ passwordError }}</div>
              </div>

              <div class="mb-3">
                <label for="regConfirmPassword" class="form-label">Confirm Password</label>
                <input type="password" class="form-control" id="regConfirmPassword" v-model="confirmPassword" required>
                <div v-if="matchError" class="form-text text-danger mt-1">{{ matchError }}</div>
              </div>

              <div v-if="apiMessage" :class="['alert py-2', isError ? 'alert-danger' : 'alert-success']" role="alert">
                {{ apiMessage }}
              </div>

              <button type="submit" class="btn btn-success w-100" :disabled="!isFormValid">
                Register
              </button>
            </form>
            
            <div class="text-center mt-3">
              <span>Already have an account? </span>
              <router-link to="/login" class="text-decoration-none">Login here</router-link>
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

const role = ref('student'); // Default selection
const email = ref('');
const password = ref('');
const confirmPassword = ref('');

const apiMessage = ref('');
const isError = ref(false);

// Validations
const isPasswordValid = computed(() => password.value.length >= 5);
const passwordError = computed(() => {
    return password.value.length > 0 && !isPasswordValid.value ? 'Password must be at least 5 characters long.' : '';
});

const passwordsMatch = computed(() => password.value === confirmPassword.value);
const matchError = computed(() => {
    return confirmPassword.value.length > 0 && !passwordsMatch.value ? 'Passwords do not match.' : '';
});

const isFormValid = computed(() => {
    return email.value.length > 0 && isPasswordValid.value && passwordsMatch.value;
});

async function register() {
    apiMessage.value = '';
    
    try {
        const response = await fetch("http://localhost:5000/api/register", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                email: email.value,
                password: password.value,
                role: role.value 
            }),
        });

        const data = await response.json();

        if (!response.ok) {
            isError.value = true;
            apiMessage.value = data.message || 'Registration failed.';
        } else {
            isError.value = false;
            apiMessage.value = 'Registration successful! Redirecting to login...';
            
            // Wait 1.5 seconds so they can read the success message, then redirect
            setTimeout(() => {
                router.push('/login');
            }, 1500);
        }
    } catch (error) {
        console.error("Network error:", error);
        isError.value = true;
        apiMessage.value = "Cannot connect to the server.";
    }
}
</script>