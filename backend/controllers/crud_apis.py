from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import utils, auth_token_required, roles_required, roles_accepted, current_user

from controllers.database import db
from controllers.models import *


class StudentProfileAPI(Resource):
    
    # Helper method to keep your dictionary mapping in exactly ONE place
    def serialize_student(self, profile):
        return {
            'id': profile.id,
            'user_id': profile.user_id,
            'roll_number': profile.roll_number,
            'first_name': profile.first_name,
            'last_name': profile.last_name,
            'date_of_birth': profile.date_of_birth.isoformat() if profile.date_of_birth else None,
            'branch': profile.branch,
            'cgpa': profile.cgpa,
            'passing_year': profile.passing_year,
            'resume_url': profile.resume_url,
            'placement_status': profile.placement_status,
            'is_blacklisted': profile.is_blacklisted,
            'created_at': profile.created_at.isoformat() if profile.created_at else None
        }

    @roles_accepted('admin', 'student')
    def get(self, student_id=None):
        # Safer way to check roles provided by Flask-Security
        is_admin = current_user.has_role('admin')

        # CASE 1: Fetching ALL students (Requires Admin)
        if not student_id:
            if not is_admin:
                return make_response(jsonify({'message': 'Unauthorized access to student lists'}), 403)
            
            profiles = StudentProfile.query.all()
            # Use list comprehension to quickly serialize all profiles
            result = [self.serialize_student(p) for p in profiles]
            return make_response(jsonify(result), 200)

        # CASE 2: Fetching ONE student (Admin, or the student themselves)
        profile = StudentProfile.query.get(student_id)
        
        if not profile:
            return make_response(jsonify({'message': 'Student profile not found'}), 404)

        # If not an admin, ensure the student is only viewing their OWN profile
        if not is_admin and current_user.student_profile.id != student_id:
            return make_response(jsonify({'message': 'Unauthorized access to student profile'}), 403)

        # If it passes the checks above, they are authorized
        return make_response(jsonify(self.serialize_student(profile)), 200)
    
    @roles_accepted('admin', 'student')
    def put(self, student_id=None):
        is_admin = current_user.has_role('admin')
        data = request.get_json()
        
        # If no ID is provided in the URL, it's the logged-in student
        if not student_id:
            if not current_user.has_role('student'):
                return make_response(jsonify({'message': 'Student ID is required.'}), 400)
            
            # Check if profile already exists
            if current_user.student_profile:
                profile = current_user.student_profile
            else:
                # CREATE the profile if it doesn't exist
                if not all(k in data for k in ['roll_number', 'first_name', 'last_name']):
                    return make_response(jsonify({'message': 'Missing required fields: roll_number, first_name, last_name'}), 400)
                
                profile = StudentProfile(user_id=current_user.id)
                db.session.add(profile)
        else:
            # Admin is updating a specific student
            profile = StudentProfile.query.get(student_id)
            if not profile:
                return make_response(jsonify({'message': 'Student profile not found'}), 404)

        # Authorization check
        if not is_admin and profile.user_id != current_user.id:
            return make_response(jsonify({'message': 'Unauthorized access to update student profile'}), 403)

        # Update fields
        for field in ['roll_number', 'first_name', 'last_name', 'date_of_birth', 'branch', 'cgpa', 'passing_year', 'resume_url']:
            if field in data:
                # Handle SQLite Date conversion safely
                if field == 'date_of_birth' and data[field]:
                    try:
                        setattr(profile, field, datetime.strptime(data[field], '%Y-%m-%d').date())
                    except ValueError:
                        return make_response(jsonify({'message': 'Invalid date format. Use YYYY-MM-DD'}), 400)
                else:
                    setattr(profile, field, data[field])

        db.session.commit()
        return make_response(jsonify({'message': 'Student profile saved successfully'}), 200)

class CompanyProfileAPI(Resource):
    # Helper method to keep your dictionary mapping in exactly ONE place
    def serialize_company(self, profile):
        return {
            'id': profile.id,
            'user_id': profile.user_id,
            'company_name': profile.company_name,
            'industry': profile.industry,
            'hr_contact_name': profile.hr_contact_name,
            'hr_contact_email': profile.hr_contact_email,
            'hr_contact_phone': profile.hr_contact_phone,
            'website': profile.website,
            'company_description': profile.company_description,
            'approval_status': profile.approval_status,
            'created_at': profile.created_at.isoformat() if profile.created_at else None
        }
    @roles_accepted('admin', 'company', 'student')
    def get(self, company_id=None):
        is_admin = current_user.has_role('admin')
        if not company_id:
            if not current_user.has_role('student'):
                if not is_admin:
                    return make_response(jsonify({'message': 'Unauthorized access to company lists'}))
                profiles = CompanyProfile.query.all()
                result = [self.serialize_company(p) for p in profiles]
                return make_response(jsonify(result), 200)
            profiles = CompanyProfile.query.filter_by(approval_status='approved').all()
            result = [self.serialize_company(p) for p in profiles]
            return make_response(jsonify(result), 200)
        if not is_admin and not current_user.has_role('student') and current_user.company_profile.id != company_id:
            return make_response(jsonify({'message': 'Unauthorized access to company profile'}), 403)
        if is_admin:
            profile = CompanyProfile.query.get(company_id)
            return make_response(jsonify(self.serialize_company(profile)))
        if current_user.has_role('student'):
            profile = CompanyProfile.query.filter_by(id=company_id, approval_status='approved').first()
            if not profile:
                return make_response(jsonify({'message': 'Company profile not found or not approved'}), 404)
            return make_response(jsonify(self.serialize_company(profile)), 200)
        if current_user.has_role('company') and current_user.company_profile.id == company_id:
            profile = CompanyProfile.query.get(company_id)
            return make_response(jsonify(self.serialize_company(profile)), 200)
    
    @roles_accepted('company', 'admin')
    def put(self, company_id=None):
        is_admin = current_user.has_role('admin')
        data = request.get_json()
        
        # If no ID is provided, assume it's the logged-in company
        if not company_id:
            if not current_user.has_role('company'):
                 return make_response(jsonify({'message': 'Company ID is required.'}), 400)
            
            if current_user.company_profile:
                profile = current_user.company_profile
            else:
                # CREATE the profile if it doesn't exist
                if 'company_name' not in data:
                    return make_response(jsonify({'message': 'Company name is required for setup.'}), 400)
                
                # New companies are 'pending' by default based on the project doc
                profile = CompanyProfile(user_id=current_user.id, approval_status='pending')
                db.session.add(profile)
        else:
            profile = CompanyProfile.query.get(company_id)
            if not profile:
                return make_response(jsonify({'message': 'Company profile not found'}), 404)

        if not is_admin and profile.user_id != current_user.id:
            return make_response(jsonify({'message': 'Unauthorized access to update company profile'}), 403)
        
        for field in ['company_name', 'industry', 'hr_contact_name', 'hr_contact_email', 'hr_contact_phone', 'website', 'company_description']:
            if field in data:
                setattr(profile, field, data[field])
                
        db.session.commit()
        return make_response(jsonify({'message': 'Company profile saved successfully'}), 200)

from datetime import datetime

# --- 2. PLACEMENT DRIVE APIs ---

class PlacementDriveListAPI(Resource):
    def serialize_drive(self, drive):
        return {
            'id': drive.id,
            'company_id': drive.company_id,
            'drive_name': drive.drive_name,
            'job_title': drive.job_title,
            'job_description': drive.job_description,
            'package_currency': drive.package_currency,
            'job_location': drive.job_location,
            'salary_package': drive.salary_package,
            'eligibility_branch': drive.eligibility_branch,
            'eligibility_cgpa': drive.eligibility_cgpa,
            'eligibility_passing_year': drive.eligibility_passing_year,
            'date_of_drive': drive.date_of_drive.isoformat() if drive.date_of_drive else None,
            'application_deadline': drive.application_deadline.isoformat() if drive.application_deadline else None,
            'status': drive.status,
            'created_at': drive.created_at.isoformat() if drive.created_at else None
        }

    @roles_accepted('admin', 'company', 'student')
    def get(self):
        is_admin = current_user.has_role('admin')
        is_student = current_user.has_role('student')
        is_company = current_user.has_role('company')

        if is_student:
            if current_user.student_profile.is_blacklisted:
                return make_response(jsonify({'message': 'Access denied: Profile is blacklisted.'}), 403)
            # Fetch upcoming/ongoing drives from APPROVED companies
            drives = PlacementDrive.query.join(CompanyProfile).filter(
                PlacementDrive.status.in_(['upcoming', 'ongoing']),
                CompanyProfile.approval_status == 'approved'
            ).all()
        
        elif is_company:
            drives = PlacementDrive.query.filter_by(company_id=current_user.company_profile.id).all()
        
        elif is_admin:
            drives = PlacementDrive.query.all()

        return make_response(jsonify([self.serialize_drive(d) for d in drives]), 200)

    @roles_accepted('company')
    def post(self):
        if current_user.company_profile.approval_status != 'approved':
            return make_response(jsonify({'message': 'Only approved companies can create drives.'}), 403)

        data = request.get_json()
        new_drive = PlacementDrive(
            company_id=current_user.company_profile.id,
            drive_name=data.get('drive_name'),
            job_title=data.get('job_title'),
            job_description=data.get('job_description'),
            package_currency=data.get('package_currency'),
            job_location=data.get('job_location'),
            salary_package=data.get('salary_package'),
            eligibility_branch=data.get('eligibility_branch'),
            eligibility_cgpa=data.get('eligibility_cgpa'),
            eligibility_passing_year=data.get('eligibility_passing_year')
        )

        if data.get('date_of_drive'):
            new_drive.date_of_drive = datetime.fromisoformat(data['date_of_drive'])
        if data.get('application_deadline'):
            new_drive.application_deadline = datetime.fromisoformat(data['application_deadline'])

        db.session.add(new_drive)
        db.session.commit()
        return make_response(jsonify({'message': 'Placement drive created successfully.', 'id': new_drive.id}), 201)

class PlacementDriveAPI(Resource):
    @roles_accepted('admin', 'company', 'student')
    def get(self, drive_id):
        drive = PlacementDrive.query.get(drive_id)
        if not drive:
            return make_response(jsonify({'message': 'Drive not found'}), 404)

        if current_user.has_role('company') and drive.company_id != current_user.company_profile.id:
            return make_response(jsonify({'message': 'Unauthorized to view this drive'}), 403)
        
        if current_user.has_role('student') and (drive.status not in ['upcoming', 'ongoing'] or drive.company.approval_status != 'approved'):
             return make_response(jsonify({'message': 'Drive is unavailable'}), 403)

        return make_response(jsonify(PlacementDriveListAPI().serialize_drive(drive)), 200)

    @roles_accepted('company')
    def put(self, drive_id):
        drive = PlacementDrive.query.get(drive_id)
        if not drive or drive.company_id != current_user.company_profile.id:
            return make_response(jsonify({'message': 'Drive not found or unauthorized'}), 404)

        data = request.get_json()
        updatable_fields = ['drive_name', 'job_title', 'job_description', 'status', 'job_location']
        for field in updatable_fields:
            if field in data:
                setattr(drive, field, data[field])

        db.session.commit()
        return make_response(jsonify({'message': 'Drive updated successfully'}), 200)

    @roles_accepted('admin', 'company')
    def delete(self, drive_id):
        drive = PlacementDrive.query.get(drive_id)
        if not drive:
            return make_response(jsonify({'message': 'Drive not found'}), 404)

        if current_user.has_role('company') and drive.company_id != current_user.company_profile.id:
            return make_response(jsonify({'message': 'Unauthorized'}), 403)

        if drive.applications:
            return make_response(jsonify({
                'message': 'Cannot delete a drive with existing applications. Please update status to cancelled instead.'
            }), 400)

        db.session.delete(drive)
        db.session.commit()
        return make_response(jsonify({'message': 'Drive deleted successfully'}), 200)

class AdminDriveApprovalAPI(Resource):
    @roles_accepted('admin')
    def put(self, drive_id):
        drive = PlacementDrive.query.get(drive_id)
        if not drive:
            return make_response(jsonify({'message': 'Drive not found'}), 404)
        
        data = request.get_json()
        # Admin can forcefully set the status (e.g., 'cancelled' to reject)
        if 'status' in data and data['status'] in ['upcoming', 'ongoing', 'completed', 'cancelled']:
            drive.status = data['status']
            db.session.commit()
            return make_response(jsonify({'message': f'Drive status updated to {drive.status}'}), 200)
        
        return make_response(jsonify({'message': 'Invalid status'}), 400)


# --- 3. APPLICATION & TRACKING APIs ---

class ApplicationListAPI(Resource):
    def serialize_application(self, app):
        return {
            'id': app.id,
            'student_id': app.student_id,
            'drive_id': app.drive_id,
            'status': app.status,
            'remark': app.remark,
            'applied_on': app.applied_on.isoformat() if app.applied_on else None
        }

    @roles_accepted('admin', 'student')
    def get(self):
        if current_user.has_role('student'):
            applications = Application.query.filter_by(student_id=current_user.student_profile.id).all()
        else:
            applications = Application.query.all()
            
        return make_response(jsonify([self.serialize_application(a) for a in applications]), 200)

    @roles_accepted('student')
    def post(self):
        student = current_user.student_profile
        
        # Constraint 1: Blacklist Check
        if student.is_blacklisted:
            return make_response(jsonify({'message': 'You are blacklisted and cannot apply to drives.'}), 403)

        data = request.get_json()
        drive_id = data.get('drive_id')
        drive = PlacementDrive.query.get(drive_id)

        if not drive or drive.status not in ['upcoming', 'ongoing']:
            return make_response(jsonify({'message': 'Invalid or unavailable drive.'}), 404)

        # Constraint 2: Duplicate Check
        existing_app = Application.query.filter_by(student_id=student.id, drive_id=drive_id).first()
        if existing_app:
            return make_response(jsonify({'message': 'You have already applied to this drive.'}), 400)

        # Constraint 3: Deadline
        if drive.application_deadline and datetime.now() > drive.application_deadline:
            return make_response(jsonify({'message': 'The application deadline has passed.'}), 400)

        # Constraint 4: Eligibility Validation
        if drive.eligibility_cgpa and (student.cgpa is None or student.cgpa < drive.eligibility_cgpa):
            return make_response(jsonify({'message': 'You do not meet the minimum CGPA criteria.'}), 400)
        
        if drive.eligibility_passing_year and student.passing_year != drive.eligibility_passing_year:
            return make_response(jsonify({'message': 'You do not meet the graduation year criteria.'}), 400)
            
        if drive.eligibility_branch and student.branch:
            # Assumes branches are stored as a comma-separated string e.g., "Computer Science, IT"
            if student.branch.lower() not in drive.eligibility_branch.lower():
                return make_response(jsonify({'message': 'Your branch is not eligible for this drive.'}), 400)

        new_app = Application(student_id=student.id, drive_id=drive.id)
        db.session.add(new_app)
        db.session.commit()
        return make_response(jsonify({'message': 'Application submitted successfully.'}), 201)

class DriveApplicationsAPI(Resource):
    @roles_accepted('company')
    def get(self, drive_id):
        drive = PlacementDrive.query.get(drive_id)
        if not drive or drive.company_id != current_user.company_profile.id:
            return make_response(jsonify({'message': 'Drive not found or unauthorized'}), 404)

        applications = Application.query.filter_by(drive_id=drive.id).all()
        return make_response(jsonify([ApplicationListAPI().serialize_application(a) for a in applications]), 200)

class ApplicationStatusAPI(Resource):
    @roles_accepted('company')
    def put(self, application_id):
        app = Application.query.get(application_id)
        if not app or app.placement_drive.company_id != current_user.company_profile.id:
            return make_response(jsonify({'message': 'Application not found or unauthorized'}), 404)

        data = request.get_json()
        if 'status' in data and data['status'] in ['applied', 'shortlisted', 'waiting', 'selected', 'rejected']:
            app.status = data['status']
        if 'remark' in data:
            app.remark = data['remark']

        db.session.commit()
        return make_response(jsonify({'message': 'Application status updated successfully'}), 200)


# --- 4. ADMIN MANAGEMENT & DASHBOARD APIs ---

class AdminCompanyApprovalAPI(Resource):
    @roles_accepted('admin')
    def put(self, company_id):
        company = CompanyProfile.query.get(company_id)
        if not company:
            return make_response(jsonify({'message': 'Company not found'}), 404)

        data = request.get_json()
        if 'approval_status' in data and data['approval_status'] in ['pending', 'approved', 'rejected', 'blacklisted']:
            company.approval_status = data['approval_status']
            db.session.commit()
            return make_response(jsonify({'message': f"Company status updated to {company.approval_status}"}), 200)
            
        return make_response(jsonify({'message': 'Invalid status'}), 400)

class AdminStudentBlacklistAPI(Resource):
    @roles_accepted('admin')
    def put(self, student_id):
        student = StudentProfile.query.get(student_id)
        if not student:
            return make_response(jsonify({'message': 'Student not found'}), 404)

        data = request.get_json()
        if 'is_blacklisted' in data:
            student.is_blacklisted = bool(data['is_blacklisted'])
            db.session.commit()
            status_text = "blacklisted" if student.is_blacklisted else "whitelisted"
            return make_response(jsonify({'message': f'Student has been {status_text}.'}), 200)
            
        return make_response(jsonify({'message': 'Invalid payload'}), 400)

class DashboardStatsAPI(Resource):
    @roles_accepted('admin')
    def get(self):
        total_students = StudentProfile.query.count()
        total_companies = CompanyProfile.query.filter_by(approval_status='approved').count()
        total_drives = PlacementDrive.query.count()

        return make_response(jsonify({
            'total_students': total_students,
            'total_approved_companies': total_companies,
            'total_drives': total_drives
        }), 200)


# --- 5. ADVANCED & JOB TRIGGER APIs ---

class InterviewScheduleAPI(Resource):
    def serialize_interview(self, interview):
        return {
            'id': interview.id,
            'application_id': interview.application_id,
            'interview_round': interview.interview_round,
            'interview_date': interview.interview_date.isoformat() if interview.interview_date else None,
            'interview_time': interview.interview_time.isoformat() if interview.interview_time else None,
            'interview_mode': interview.interview_mode,
            'meeting_link_or_venue': interview.meeting_link_or_venue,
            'status': interview.status
        }

    @roles_accepted('company', 'student')
    def get(self, application_id):
        app = Application.query.get(application_id)
        if not app:
            return make_response(jsonify({'message': 'Application not found'}), 404)

        if current_user.has_role('student') and app.student_id != current_user.student_profile.id:
            return make_response(jsonify({'message': 'Unauthorized'}), 403)
        
        if current_user.has_role('company') and app.placement_drive.company_id != current_user.company_profile.id:
            return make_response(jsonify({'message': 'Unauthorized'}), 403)

        interviews = InterviewSchedule.query.filter_by(application_id=application_id).all()
        return make_response(jsonify([self.serialize_interview(i) for i in interviews]), 200)

    @roles_accepted('company')
    def post(self, application_id):
        app = Application.query.get(application_id)
        if not app or app.placement_drive.company_id != current_user.company_profile.id:
            return make_response(jsonify({'message': 'Application not found or unauthorized'}), 404)

        if app.status not in ['shortlisted', 'selected']:
            return make_response(jsonify({'message': 'Cannot schedule an interview unless student is shortlisted.'}), 400)

        data = request.get_json()
        new_interview = InterviewSchedule(
            application_id=app.id,
            interview_round=data.get('interview_round'),
            interview_mode=data.get('interview_mode'),
            meeting_link_or_venue=data.get('meeting_link_or_venue'),
            status='scheduled'
        )
        
        # Note: Proper datetime/time parsing required based on frontend payload formatting
        if data.get('interview_date'):
            new_interview.interview_date = datetime.fromisoformat(data['interview_date'])
        if data.get('interview_time'):
            new_interview.interview_time = datetime.strptime(data['interview_time'], '%H:%M:%S').time()

        db.session.add(new_interview)
        db.session.commit()
        return make_response(jsonify({'message': 'Interview scheduled successfully', 'id': new_interview.id}), 201)

class TriggerCSVExportAPI(Resource):
    @roles_accepted('student')
    def post(self):
        # In a real scenario, this is where you call your Celery task.
        # Example: export_student_history_task.delay(current_user.student_profile.id)
        
        return make_response(jsonify({
            'message': 'Export job has been triggered. You will receive an alert once it is completed.'
        }), 202)




        
