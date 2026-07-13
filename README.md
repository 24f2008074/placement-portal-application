# \# 🎓 Campus Placement Management Portal (PPA)

# 

# A comprehensive, full-stack \*\*Placement Portal Application (PPA)\*\* designed to bridge the gap between \*\*University Administration\*\*, \*\*Recruiting Companies\*\*, and \*\*Students\*\*. The platform automates the complete campus recruitment lifecycle—from company approvals and placement drive creation to student applications, interview scheduling, and automated offer letter generation.

# 

# \---

# 

# \# 🚀 Key Features by Role

# 

# \## 🛡️ Admin (Institute Placement Cell)

# 

# \- \*\*Pre-existing Superuser:\*\* The platform is managed by a single, secure Admin role (no public admin registration).

# \- \*\*Approval Workflow:\*\* Approve or reject incoming company registrations and placement drives.

# \- \*\*Platform Moderation:\*\* View, search, blacklist, or deactivate malicious companies or students.

# \- \*\*Dynamic Analytics:\*\* Monitor real-time platform statistics through a Chart.js dashboard.

# \- \*\*Automated Reporting:\*\* Receive an automated HTML summary report of platform activity on the first day of every month using Celery Beat.

# 

# \---

# 

# \## 🏢 Company

# 

# \- \*\*Profile Management:\*\* Register and maintain a detailed company profile including HR contacts, website, and company description.

# \- \*\*Placement Drives:\*\* Create and manage placement drives with eligibility criteria such as CGPA, branch, and graduation year.

# \- \*\*Applicant Tracking:\*\* View applications, shortlist candidates, and update application statuses dynamically.

# \- \*\*Interview Scheduling:\*\* Schedule multiple interview rounds (Online/Offline) and finalize candidate selections.

# \- \*\*Offer Generation (Bonus):\*\* Automatically generate and issue dummy offer letters for selected students.

# 

# \---

# 

# \## 🧑‍🎓 Student

# 

# \- \*\*Academic Profile:\*\* Register and maintain academic details including CGPA, branch, and resume URL.

# \- \*\*Smart Job Board:\*\* Browse approved placement drives with automatic eligibility filtering.

# \- \*\*Application Management:\*\* Apply for drives, monitor application status, and view interview schedules.

# \- \*\*History Export:\*\* Trigger an asynchronous background task to export placement history as a downloadable CSV.

# \- \*\*Offer Reception:\*\* View and download official offer letters after final selection.

# 

# \---

# 

# \# 🛠️ Technology Stack

# 

# \## Frontend

# 

# \- Vue.js (Vue 3)

# \- Vue Router (Single Page Application)

# \- Bootstrap 5

# \- Chart.js

# 

# \## Backend

# 

# \- Flask

# \- Flask-RESTful

# \- Flask-Security

# \- SQLite

# \- SQLAlchemy

# 

# \## Performance \& Background Processing

# 

# \- Redis (Caching \& Message Broker)

# \- Celery (Background Jobs)

# \- Celery Beat (Scheduled Tasks)

# 

# \---

# 

# \# ⚙️ Installation \& Setup

# 

# \## 1. Prerequisites

# 

# Ensure the following software is installed:

# 

# \- Python 3.10+

# \- Redis Server

# &#x20; - \*\*Windows (WSL):\*\*

# &#x20;   ```bash

# &#x20;   sudo service redis-server start

# &#x20;   ```

# \- Node.js and npm (only if using a separate Vue CLI frontend)

# 

# \---

# 

# \## 2. Clone the Repository

# 

# ```bash

# git clone <your-repository-url>

# cd placement-portal-application

# ```

# 

# \---

# 

# \## 3. Create a Virtual Environment

# 

# ```bash

# python -m venv .venv

# ```

# 

# \### Activate the Environment

# 

# \*\*Windows\*\*

# 

# ```bash

# .venv\\Scripts\\activate

# ```

# 

# \*\*macOS / Linux\*\*

# 

# ```bash

# source .venv/bin/activate

# ```

# 

# \---

# 

# \## 4. Install Dependencies

# 

# ```bash

# pip install -r requirements.txt

# ```

# 

# > \*\*Note:\*\* If using `uv`, avoid `uv run` because it may automatically downgrade Celery versions.

# 

# \---

# 

# \# ▶️ Running the Application

# 

# Since the application uses asynchronous workers and scheduled tasks, run the following services in \*\*three separate terminals\*\*.

# 

# Ensure the virtual environment is activated in each terminal.

# 

# \---

# 

# \## Terminal 1 — Start Flask Application

# 

# ```bash

# python app.py

# ```

# 

# The application will be available at:

# 

# ```

# http://localhost:5000

# ```

# 

# (or your configured port)

# 

# \---

# 

# \## Terminal 2 — Start Celery Worker

# 

# Processes background tasks such as CSV exports.

# 

# > \*\*Windows users:\*\* The `--pool=solo` flag is required.

# 

# ```bash

# celery -A app.celery worker --pool=solo --loglevel=info

# ```

# 

# \---

# 

# \## Terminal 3 — Start Celery Beat Scheduler

# 

# Runs scheduled daily/monthly background jobs.

# 

# ```bash

# celery -A app.celery beat --loglevel=info

# ```

# 

# \---

# 

# \# 📖 User Guide

# 

# \## 🛡️ Admin Workflow

# 

# 1\. Open the login page.

# 2\. Sign in using the pre-configured administrator account (e.g., `admin@gmail.com`).

# 3\. View platform analytics from the dashboard.

# 4\. Approve or reject company registrations.

# 5\. Review and approve placement drives.

# 6\. Manage users by blacklisting or deactivating malicious accounts.

# 

# \---

# 

# \## 🏢 Company Workflow

# 

# 1\. Register a company account.

# 2\. Wait for administrator approval.

# 3\. Log in after approval.

# 4\. Create a placement drive by specifying:

# &#x20;  - Job role

# &#x20;  - Salary package

# &#x20;  - Eligibility criteria

# 5\. Wait for admin approval of the drive.

# 6\. Review incoming student applications.

# 7\. Shortlist candidates.

# 8\. Schedule interview rounds.

# 9\. Mark selected candidates.

# 10\. Generate and issue offer letters.

# 

# \---

# 

# \## 🧑‍🎓 Student Workflow

# 

# 1\. Register a student account.

# 2\. Complete the academic profile:

# &#x20;  - Branch

# &#x20;  - CGPA

# &#x20;  - Resume URL

# 3\. Browse the Job Board.

# 4\. View only placement drives for which eligibility criteria are satisfied.

# 5\. Apply for eligible drives.

# 6\. Track application status.

# 7\. View interview schedules and links.

# 8\. Download offer letters upon selection.

# 9\. Export placement history to CSV using the asynchronous export feature.

# 

# \---

# 

# \# 📌 Application Architecture Summary

# 

# ```

# Students

# &#x20;     │

# &#x20;     ▼

# Vue.js Frontend

# &#x20;     │

# REST APIs

# &#x20;     │

# &#x20;     ▼

# Flask Backend

# &#x20;     │

# &#x20;┌────┼──────────────┐

# &#x20;│    │              │

# &#x20;▼    ▼              ▼

# SQLite Redis      Celery

# &#x20;DB    Cache      Workers

# &#x20;                   │

# &#x20;                   ▼

# &#x20;           CSV Export Jobs

# 

# Celery Beat

# &#x20;     │

# &#x20;     ▼

# Scheduled Monthly Reports

# ```

# 

# \---

# 

# \# ✨ Highlights

# 

# \- Role-Based Access Control (Admin, Company, Student)

# \- Smart eligibility filtering for placement drives

# \- Placement drive approval workflow

# \- Interview scheduling system

# \- Automated offer letter generation

# \- CSV export using Celery background workers

# \- Monthly automated reports using Celery Beat

# \- Redis-powered caching

# \- Responsive Bootstrap UI

# \- Interactive analytics dashboard using Chart.js

