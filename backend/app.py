from flask import Flask
from flask_security import Security
from flask_restful import Api

from controllers.database import db
from controllers.config import Config
from controllers.user_datastore import user_datastore

from controllers.authentication_apis import LoginAPI, LogoutAPI, RegisterAPI
from controllers.crud_apis import *
from celery_setup import make_celery
from flask_cors import CORS
from controllers.cache import cache
def createApp():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    cache.init_app(app)
    security = Security(app, user_datastore)
    
    # Prefix added here, so all resources below will automatically start with /api
    api = Api(app, prefix='/api') 

    with app.app_context():
        db.create_all()

        admin_role = user_datastore.find_or_create_role(name = "admin", description = "Administrator")
        student_role = user_datastore.find_or_create_role(name = "student", description = "Student")
        company_role = user_datastore.find_or_create_role(name = "company", description = "Company")

        if not user_datastore.find_user(email = 'admin@gmail.com'):
            user_datastore.create_user(
                email = 'admin@gmail.com', 
                password = 'admin', 
                roles = [admin_role]
            )

        db.session.commit()

    return app, api


app, api = createApp()
# --- Authentication APIs ---


CORS(app)

celery = make_celery(app)

api.add_resource(LoginAPI, '/login')
api.add_resource(LogoutAPI, '/logout')
api.add_resource(RegisterAPI, '/register')

# --- 1. Profile Management APIs ---
api.add_resource(StudentProfileAPI, '/student/profile', '/student/<int:student_id>')
api.add_resource(CompanyProfileAPI, '/company/profile', '/company/<int:company_id>')

# --- 2. Placement Drive APIs ---
api.add_resource(PlacementDriveListAPI, '/drives')
api.add_resource(PlacementDriveAPI, '/drives/<int:drive_id>')
api.add_resource(AdminDriveApprovalAPI, '/admin/drives/<int:drive_id>/status')

# --- 3. Application & Tracking APIs ---
api.add_resource(ApplicationListAPI, '/applications')
api.add_resource(DriveApplicationsAPI, '/drives/<int:drive_id>/applications')
api.add_resource(ApplicationStatusAPI, '/applications/<int:application_id>/status')

# --- 4. Admin Management & Dashboard APIs ---
api.add_resource(AdminCompanyApprovalAPI, '/admin/companies/<int:company_id>/status')
api.add_resource(AdminStudentBlacklistAPI, '/admin/students/<int:student_id>/blacklist')
api.add_resource(DashboardStatsAPI, '/admin/dashboard-stats')

# --- 5. Advanced & Job Trigger APIs ---
api.add_resource(InterviewScheduleAPI, '/applications/<int:application_id>/interviews')
api.add_resource(TriggerCSVExportAPI, '/student/export-history')

# CHANGED: Removed the /api from the start of these two strings
api.add_resource(CompanyInterviewsListAPI, '/company/interviews')
api.add_resource(InterviewDetailAPI, '/interviews/<int:interview_id>')

api.add_resource(OfferLetterAPI, '/applications/<int:application_id>/offer')

if __name__ == "__main__":
    app.run(debug = True)