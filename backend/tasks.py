import csv
import os
from app import celery, app
from controllers.models import Application, StudentProfile, CompanyProfile, PlacementDrive # <--- ADDED PlacementDrive HERE
from datetime import datetime, timedelta

@celery.task()
def export_student_history_csv(student_user_id, email_to_send_alert):
    # The app context allows Celery to talk to the Flask database securely
    with app.app_context():
        # 1. Find the student
        profile = StudentProfile.query.filter_by(user_id=student_user_id).first()
        if not profile:
            return "Profile not found"

        # 2. Get all their applications
        applications = Application.query.filter_by(student_id=profile.id).all()

        # 3. Create a safe folder to store the exports
        export_dir = os.path.join(app.root_path, 'static', 'exports')
        os.makedirs(export_dir, exist_ok=True)
        
        filepath = os.path.join(export_dir, f'application_history_{profile.roll_number}.csv')

        # 4. Generate the CSV file based exactly on the project document attributes
        with open(filepath, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['Student ID', 'Company Name', 'Drive Title', 'Application Status', 'Date Applied'])

            for app_record in applications:
                drive = app_record.placement_drive
                company = CompanyProfile.query.get(drive.company_id)
                company_name = company.company_name if company else "Unknown"

                writer.writerow([
                    profile.roll_number,
                    company_name,
                    drive.job_title,
                    app_record.status.upper(),
                    app_record.applied_on.strftime('%Y-%m-%d')
                ])

        # 5. Simulate sending the email alert to the terminal!
        print("\n" + "="*60)
        print("📧 NOTIFICATION ALERT: Background Job Complete!")
        print(f"To: {email_to_send_alert}")
        print(f"Subject: Your CSV Export is Ready!")
        print(f"Message: Your application history has been successfully exported to: {filepath}")
        print("="*60 + "\n")

        return "Export Complete"
    
# --- SCHEDULED JOBS ---

@celery.task()
def daily_deadline_reminders():
    with app.app_context():
        # In a real app, you'd query the DB for drives expiring tomorrow
        # drives = PlacementDrive.query.filter(...).all()
        
        print("\n" + "*"*60)
        print(f"⏰ [DAILY CRON] Executing Daily Reminders at {datetime.now().strftime('%H:%M:%S')}")
        print("📧 NOTIFICATION ALERT: Sending G-Chat Webhooks & Emails to Students...")
        print("Message: 'Reminder: You have upcoming placement drive deadlines tomorrow!'")
        print("*"*60 + "\n")
        
        return "Daily reminders sent!"

@celery.task()
def monthly_admin_report():
    with app.app_context():
        # Quickly fetch real stats for the admin report
        total_drives = PlacementDrive.query.count()
        total_students = StudentProfile.query.count()
        
        print("\n" + "="*60)
        print(f"📊 [MONTHLY CRON] Generating Monthly Activity Report at {datetime.now().strftime('%H:%M:%S')}")
        print("📧 NOTIFICATION ALERT: Sending HTML Email to Admin (admin@gmail.com)...")
        print(f"Report Summary: {total_drives} Drives Conducted, {total_students} Students Registered.")
        print("="*60 + "\n")
        
        return "Monthly report generated!"