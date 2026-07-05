import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    // --- PUBLIC ROUTES ---
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('../views/RegisterView.vue'),
    },

    // --- STUDENT ROUTES ---
    {
      path: '/student/dashboard',
      name: 'student-dashboard',
      component: () => import('../views/student/StudentDashboardView.vue'),
      meta: { requiresAuth: true, role: 'student' }
    },
    {
      path: '/student/history',
      name: 'student-history',
      component: () => import('../views/student/StudentHistoryView.vue'),
      meta: { requiresAuth: true, role: 'student' }
    },
    {
      path: '/student/profile',
      name: 'student-profile',
      component: () => import('../views/student/StudentProfileView.vue'),
      meta: { requiresAuth: true, role: 'student' }
    },

    // --- COMPANY ROUTES ---
    {
      path: '/company/dashboard',
      name: 'company-dashboard',
      component: () => import('../views/company/CompanyDashboardView.vue'),
      meta: { requiresAuth: true, role: 'company' }
    },
    {
      path: '/company/drives',
      name: 'company-drives',
      component: () => import('../views/company/CompanyDrivesView.vue'),
      meta: { requiresAuth: true, role: 'company' }
    },
    {
      path: '/company/drives/:driveId/applicants',
      name: 'company-applicants',
      component: () => import('../views/company/CompanyApplicantsView.vue'),
      meta: { requiresAuth: true, role: 'company' }
    },
    {
      path: '/company/profile',
      name: 'company-profile',
      component: () => import('../views/company/CompanyProfileView.vue'),
      meta: { requiresAuth: true, role: 'company' }
    },

    // --- ADMIN ROUTES ---
    {
      path: '/admin/dashboard',
      name: 'admin-dashboard',
      component: () => import('../views/admin/AdminDashboardView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/companies',
      name: 'admin-companies',
      component: () => import('../views/admin/AdminManageCompaniesView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/students',
      name: 'admin-students',
      component: () => import('../views/admin/AdminManageStudentsView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/drives',
      name: 'admin-drives',
      component: () => import('../views/admin/AdminManageDrivesView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/applications',
      name: 'admin-applications',
      component: () => import('../views/admin/AdminManageApplicationsView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/company/interviews',
      name: 'company-interviews',
      component: () => import('../views/company/CompanyInterviewsView.vue'),
      meta: { requiresAuth: true, role: 'company' }
    },
  ],
})

// --- ROLE-BASED NAVIGATION GUARD ---
// --- ROLE-BASED NAVIGATION GUARD ---
router.beforeEach((to, from) => {
  const token = sessionStorage.getItem('token');
  const userRole = sessionStorage.getItem('role');

  // Check if the route requires authentication
  if (to.meta.requiresAuth) {
    
    // 1. If no token, kick them to login
    if (!token) {
      return { name: 'login' };
    } 
    
    // 2. If they have a token, but the wrong role for this route, redirect them safely
    if (to.meta.role && to.meta.role !== userRole) {
      if (userRole === 'admin') return { name: 'admin-dashboard' };
      if (userRole === 'company') return { name: 'company-dashboard' };
      if (userRole === 'student') return { name: 'student-dashboard' };
      
      // CRITICAL FIX: If the role is missing/corrupted, log them out instead of infinite looping!
      sessionStorage.removeItem('token');
      sessionStorage.removeItem('role');
      return { name: 'login' };
    }
    
    // 3. Authorized! Let them through
    return true;
  } 
  
  // If the route is public (like /login or /register)
  else {
    // Prevent logged-in users from visiting the login/register pages again
    if ((to.name === 'login' || to.name === 'register') && token) {
      if (userRole === 'admin') return { name: 'admin-dashboard' };
      if (userRole === 'company') return { name: 'company-dashboard' };
      if (userRole === 'student') return { name: 'student-dashboard' };
      
      // Safety net
      sessionStorage.removeItem('token');
      sessionStorage.removeItem('role');
    }
    
    return true;
  }
});

export default router