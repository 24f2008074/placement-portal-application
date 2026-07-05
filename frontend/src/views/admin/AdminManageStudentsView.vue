<template>
  <div class="d-flex justify-content-between align-items-center mb-4">
      <h2>Manage Students</h2>
      <input type="text" class="form-control w-25" placeholder="Search by name or roll no..." v-model="searchQuery">
    

    <div v-if="loading" class="text-center mt-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else class="card shadow-sm">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-dark">
            <tr>
              <th>Roll Number</th>
              <th>Name</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="student in filteredStudents" :key="student.id">
              <td><strong>{{ student.roll_number || 'N/A' }}</strong></td>
              <td>
                <a href="#" class="text-primary text-decoration-none fw-bold" @click.prevent="openStudentModal(student.id)">
                  {{ student.first_name }} {{ student.last_name }}
                </a>
              </td>
              <td>{{ student.branch || '-' }}</td>
              <td>{{ student.cgpa || '-' }}</td>
              <td>
                <span v-if="student.is_blacklisted" class="badge bg-danger">Blacklisted</span>
                <span v-else class="badge bg-success">Active</span>
              </td>
              <td>
                <button 
                  v-if="!student.is_blacklisted" 
                  class="btn btn-sm btn-outline-danger" 
                  @click="toggleBlacklist(student, true)">
                  Blacklist
                </button>
                <button 
                  v-else 
                  class="btn btn-sm btn-outline-success" 
                  @click="toggleBlacklist(student, false)">
                  Remove Blacklist
                </button>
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

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';

const students = ref([]);
const loading = ref(true);

// Modal State
const activeStudent = ref(null);

onMounted(fetchStudents);

async function fetchStudents() {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch("http://localhost:5000/api/student/profile", {
      headers: { "Authentication-Token": token }
    });
    if (response.ok) {
      students.value = await response.json();
    }
  } catch (err) {
    console.error("Failed to load students", err);
  } finally {
    loading.value = false;
  }
}

// OPEN MODAL FUNCTION
async function openStudentModal(studentId) {
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch(`http://localhost:5000/api/student/${studentId}`, { 
      headers: { "Authentication-Token": token } 
    });
    if (response.ok) {
      activeStudent.value = await response.json();
    }
  } catch (err) {
    console.error("Failed to load student profile", err);
  }
}

async function toggleBlacklist(student, status) {
  if (!confirm(`Are you sure you want to ${status ? 'blacklist' : 'whitelist'} this student?`)) return;
  
  const token = sessionStorage.getItem('token');
  try {
    const response = await fetch(`http://localhost:5000/api/admin/students/${student.id}/blacklist`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        "Authentication-Token": token
      },
      body: JSON.stringify({ is_blacklisted: status })
    });
    
    if (response.ok) {
      student.is_blacklisted = status;
    } else {
      alert("Failed to update student status.");
    }
  } catch (err) {
    alert("Error connecting to server.");
  }
}


const searchQuery = ref('');

const filteredStudents = computed(() => {
  if (!searchQuery.value) return students.value;
  const lowerCaseQuery = searchQuery.value.toLowerCase();
  return students.value.filter(s => {
    const fullName = `${s.first_name} ${s.last_name}`.toLowerCase();
    const roll = (s.roll_number || '').toLowerCase();
    return fullName.includes(lowerCaseQuery) || roll.includes(lowerCaseQuery);
  });
});

</script>