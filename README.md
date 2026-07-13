# \# 🎓 Campus Placement Management Portal (PPA)

# 

# A comprehensive, full-stack Placement Portal Application (PPA) designed to bridge the gap between University Administration, Recruiting Companies, and Students. This platform automates the campus recruitment lifecycle, from company approvals and placement drive creation to student applications, interview scheduling, and automated offer letter generation.

# 

# \---

# 

# \## 🚀 Key Features by Role

# 

# \### 🛡️ Admin (Institute Placement Cell)

# \* \*\*Pre-existing Superuser:\*\* The platform is managed by a single, secure Admin role (no public admin registration).

# \* \*\*Approval Workflow:\*\* Approve or reject incoming company registrations and placement drives.

# \* \*\*Platform Moderation:\*\* View, search, and blacklist/deactivate malicious companies or students.

# \* \*\*Dynamic Analytics:\*\* View real-time platform statistics via a dynamic Chart.js dashboard.

# \* \*\*Automated Reporting:\*\* Receives an automated HTML summary report of platform activity on the first of every month via Celery Beat.

# 

# \### 🏢 Company

# \* \*\*Profile Management:\*\* Register and maintain a detailed corporate profile (HR contacts, website, descriptions).

# \* \*\*Placement Drives:\*\* Create and manage placement drives with strict eligibility criteria (CGPA, Branch, Year).

# \* \*\*Applicant Tracking:\*\* View student applications, shortlist candidates, and update application statuses dynamically.

# \* \*\*Interview Scheduling:\*\* Schedule multiple rounds of interviews (Online/Offline) and finalize selection results.

# \* \*\*Offer Generation (Bonus):\*\* Automatically generate and issue official Dummy Offer Letters to selected students.

# 

# \### 🧑‍🎓 Student

# \* \*\*Academic Profile:\*\* Register and maintain an academic profile including CGPA, branch, and resume URL.

# \* \*\*Smart Job Board:\*\* View and search approved placement drives. The board automatically filters out drives the student is ineligible for.

# \* \*\*Application Management:\*\* Apply to drives, track real-time application statuses, and view interview schedules.

# \* \*\*History Export:\*\* Trigger an asynchronous background job to export placement application history into a downloadable CSV file.

# \* \*\*Offer Reception:\*\* View and download official offer letters upon final selection.

# 

# \---

# 

# \## 🛠️ Technology Stack

# 

# \*\*Frontend\*\*

# \* Vue.js (Vue 3) \& Vue Router (Single Page Application)

# \* Bootstrap 5 (Responsive UI \& Styling)

# \* Chart.js (Data Visualization)

# 

# \*\*Backend\*\*

# \* Flask \& Flask-RESTful (REST API Architecture)

# \* Flask-Security (Token-based Role-Based Access Control)

# \* SQLite \& SQLAlchemy (Database \& ORM)

# 

# \*\*Performance \& Asynchronous Tasks\*\*

# \* Redis (API Caching \& Message Broker)

# \* Celery \& Celery Beat (Background Batch Jobs \& Cron Scheduling)

# 

# \---

# 

# \## ⚙️ Installation \& Setup

# 

# \### 1. Prerequisites

# Ensure you have the following installed on your system:

# \* Python 3.10+

# \* Redis Server (If on Windows, run via WSL: `sudo service redis-server start`)

# \* Node.js \& npm (If running a separate Vue CLI setup, otherwise ignore if served via Flask)

# 

# \### 2. Clone and Environment Setup

# Clone the repository and set up your Python virtual environment:

# ```bash

# git clone <your-repository-url>

# cd placement-portal-application

# 

# \# Create and activate a virtual environment

# python -m venv .venv

# 

# \# On Windows:

# .venv\\Scripts\\activate

# \# On Mac/Linux:

# source .venv/bin/activate

# 3\. Install Dependencies

# Install the required Python packages:

# 

# Bash

# pip install -r requirements.txt

# (Note: If utilizing uv, avoid using uv run to prevent automatic downgrading of Celery versions).

# 

# 🏃‍♂️ Running the Application

# Because this application utilizes asynchronous background workers and caching, you will need to run a few services simultaneously. Open three separate terminal windows (ensure your .venv is activated in all of them).

# 

# Terminal 1: Start the Flask Backend \& UI

# 

# Bash

# python app.py

# The application will now be accessible at http://localhost:5000 (or your configured port).

# 

# Terminal 2: Start the Celery Worker

# This processes user-triggered background jobs like CSV exports.

# 

# Bash

# \# On Windows, the --pool=solo flag is strictly required!

# celery -A app.celery worker --pool=solo --loglevel=info

# Terminal 3: Start the Celery Beat Scheduler

# This acts as the alarm clock for automated daily/monthly cron jobs.

# 

# Bash

# celery -A app.celery beat --loglevel=info

# 📖 How to Use the App (User Guide)

# 1\. The Admin Experience

# Navigate to the login page and authenticate using the pre-configured Admin credentials (e.g., admin@gmail.com).

# 

# On the Dashboard, view the Chart.js analytics to see current platform engagement.

# 

# Navigate to Manage Companies to approve pending registrations so companies can access the platform.

# 

# Navigate to Manage Drives to review and approve job postings.

# 

# 2\. The Company Experience

# Register a new account as a Company.

# 

# Wait for the Admin to approve your account.

# 

# Once approved, log in and click Create Placement Drive. Fill in the job details, salary package, and strict eligibility criteria.

# 

# Wait for Admin approval on the drive.

# 

# Go to View Applicants. As students apply, you can change their status to Shortlisted, schedule an interview, and finally mark them as Selected to trigger the Generate Offer Letter workflow.

# 

# 3\. The Student Experience

# Register a new account as a Student and complete your academic profile (Branch, CGPA).

# 

# Navigate to the Job Board. You will only see approved drives. If your CGPA is too low for a specific drive, the system will prevent you from applying.

# 

# Click Apply on an eligible drive.

# 

# Go to My Applications to view your current status, interview links, and eventually download your official Offer Letter.

# 

# Click Export History to CSV to trigger the Celery background worker, which will generate a downloadable file of your activity.

