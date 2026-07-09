from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import utils, auth_token_required, roles_required, roles_accepted, current_user

from controllers.database import db
from controllers.models import *

from controllers.cache import cache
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

    
# ADD 'company' to the accepted roles
    @roles_accepted('admin', 'student', 'company')
    def get(self, student_id=None):
        is_admin = current_user.has_role('admin')
        is_company = current_user.has_role('company') # NEW

        if not student_id:
            if current_user.has_role('student'):
                profile = current_user.student_profile
                if not profile:
                    return make_response(jsonify({}), 200) # Return empty object if not created yet
                return make_response(jsonify(self.serialize_student(profile)), 200)
            
            # If Admin is logged in without an ID, return ALL students
            elif is_admin:
                profiles = StudentProfile.query.all()
                return make_response(jsonify([self.serialize_student(p) for p in profiles]), 200)
            else:
                return make_response(jsonify({'message': 'Unauthorized'}), 403)

            # ... (keep existing logic for no ID) ...
        else:
            profile = StudentProfile.query.get(student_id)
            if not profile:
                return make_response(jsonify({'message': 'Student profile not found'}), 404)
            # ALLOW company and admin to bypass the ownership check
            if not is_admin and not is_company and current_user.student_profile.id != student_id:
                return make_response(jsonify({'message': 'Unauthorized access'}), 403)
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
            # If Company is logged in, return THEIR profile
            if current_user.has_role('company'):
                profile = current_user.company_profile
                if not profile:
                    return make_response(jsonify({}), 200)
                return make_response(jsonify(self.serialize_company(profile)), 200)
            
            # If Student is logged in, return APPROVED companies
            elif current_user.has_role('student'):
                profiles = CompanyProfile.query.filter_by(approval_status='approved').all()
                return make_response(jsonify([self.serialize_company(p) for p in profiles]), 200)
            
            # If Admin is logged in, return ALL companies
            elif is_admin:
                profiles = CompanyProfile.query.all()
                return make_response(jsonify([self.serialize_company(p) for p in profiles]), 200)
        else:
            profile = CompanyProfile.query.get(company_id)
            if not profile:
                return make_response(jsonify({'message': 'Company profile not found'}), 404)
            if current_user.has_role('student') and profile.approval_status != 'approved':
                return make_response(jsonify({'message': 'Company not approved'}), 404)
            if not is_admin and current_user.has_role('company') and current_user.company_profile.id != company_id:
                return make_response(jsonify({'message': 'Unauthorized'}), 403)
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
        company = CompanyProfile.query.get(drive.company_id)
        
        return {
            'id': drive.id,
            'company_id': drive.company_id,
            'company_name': company.company_name if company else 'Unknown Company',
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
            'applicant_count': len(drive.applications) # ADD THIS LINE
        }

    @roles_accepted('admin', 'company', 'student')
    @cache.cached(timeout=60)
    def get(self):
        is_admin = current_user.has_role('admin')
        is_student = current_user.has_role('student')
        is_company = current_user.has_role('company')

        if is_student:
            # FIX: Prevent crash if student profile doesn't exist yet
            if getattr(current_user, 'student_profile', None) is None:
                return make_response(jsonify({'message': 'Please complete your profile setup first.'}), 403)
                
            if current_user.student_profile.is_blacklisted:
                return make_response(jsonify({'message': 'Access denied: Profile is blacklisted.'}), 403)
            
            drives = PlacementDrive.query.join(CompanyProfile).filter(
                PlacementDrive.status.in_(['upcoming', 'ongoing']),
                CompanyProfile.approval_status == 'approved'
            ).all()
        
        elif is_company:
            # FIX: Check if company profile exists
            if getattr(current_user, 'company_profile', None) is None:
                return make_response(jsonify([]), 200)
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
        cache.clear()
        return make_response(jsonify({'message': 'Placement drive created successfully.', 'id': new_drive.id}), 201)

class PlacementDriveAPI(Resource):
    @roles_accepted('admin', 'company', 'student')
    def get(self, drive_id):
        # ... (Your existing GET code remains exactly the same) ...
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
        
        # Safe fields that the company is allowed to update
        updatable_fields = [
            'drive_name', 'job_title', 'job_description', 'package_currency', 
            'job_location', 'salary_package', 'eligibility_branch', 
            'eligibility_cgpa', 'eligibility_passing_year'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(drive, field, data[field])
                
        if data.get('date_of_drive'):
            drive.date_of_drive = datetime.fromisoformat(data['date_of_drive'])
        if data.get('application_deadline'):
            drive.application_deadline = datetime.fromisoformat(data['application_deadline'])

        # THE CRITICAL LOGIC: Force status back to pending upon edit!
        drive.status = 'pending'

        db.session.commit()
        cache.clear()
        return make_response(jsonify({'message': 'Drive updated. It has been reset to Pending for Admin re-approval.'}), 200)

    @roles_accepted('admin', 'company')
    def delete(self, drive_id):
        # ... (Your existing DELETE code remains exactly the same) ...
        drive = PlacementDrive.query.get(drive_id)
        if not drive:
            return make_response(jsonify({'message': 'Drive not found'}), 404)
        if current_user.has_role('company') and drive.company_id != current_user.company_profile.id:
            return make_response(jsonify({'message': 'Unauthorized'}), 403)
        if drive.applications:
            return make_response(jsonify({'message': 'Cannot delete a drive with applications.'}), 400)
        db.session.delete(drive)
        db.session.commit()
        cache.clear()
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
            cache.clear()
            return make_response(jsonify({'message': f'Drive status updated to {drive.status}'}), 200)
        
        return make_response(jsonify({'message': 'Invalid status'}), 400)


# --- 3. APPLICATION & TRACKING APIs ---
class ApplicationListAPI(Resource):
    def serialize_application(self, app):
        company = CompanyProfile.query.get(app.placement_drive.company_id)
        student = StudentProfile.query.get(app.student_id)
        
        # Grab the latest interview round if any exist
        latest_interview = None
        if app.interview_schedules:
            # Sort by round number and grab the highest one
            latest_interview = sorted(app.interview_schedules, key=lambda i: i.interview_round)[-1]
        
        return {
            'id': app.id,
            'student_id': app.student_id,
            'student_name': f"{student.first_name} {student.last_name}" if student else "Unknown",
            'student_roll': student.roll_number if student else "Unknown",
            'drive_id': app.drive_id,
            'job_title': app.placement_drive.job_title,
            'company_id': company.id if company else None,
            'company_name': company.company_name if company else 'Unknown Company',
            'status': app.status,
            'remark': app.remark,
            'applied_on': app.applied_on.isoformat() if app.applied_on else None,
            
            # --- EXTRACT FROM INTERVIEWSCHEDULE TABLE ---
            'interview_round': latest_interview.interview_round if latest_interview else None,
            'interview_mode': latest_interview.interview_mode if latest_interview else None,
            # Format the datetime object to just grab the date part for the frontend
            'interview_date': latest_interview.interview_date.strftime('%Y-%m-%d') if latest_interview and latest_interview.interview_date else None,
            'interview_time': latest_interview.interview_time.strftime('%H:%M') if latest_interview and latest_interview.interview_time else None,
            'meeting_link_or_venue': latest_interview.meeting_link_or_venue if latest_interview else None
        }

    @roles_accepted('admin', 'student')
    def get(self):
        if current_user.has_role('student'):
            applications = Application.query.filter_by(student_id=current_user.student_profile.id).all()
        else:
            applications = Application.query.all()
            
        return make_response(jsonify([self.serialize_application(a) for a in applications]), 200)

    from sqlalchemy.exc import IntegrityError

from sqlalchemy.exc import IntegrityError

# --- 3. APPLICATION & TRACKING APIs ---

class ApplicationListAPI(Resource):
    def serialize_application(self, app):
        company = CompanyProfile.query.get(app.placement_drive.company_id)
        student = StudentProfile.query.get(app.student_id)
        
        latest_interview = None
        if app.interview_schedules:
            latest_interview = sorted(app.interview_schedules, key=lambda i: i.interview_round)[-1]
            
        # NEW: Fetch the Offer Letter if it exists!
        offer = app.offer_letter 
        
        return {
            'id': app.id,
            'student_id': app.student_id,
            'student_name': f"{student.first_name} {student.last_name}" if student else "Unknown",
            'student_roll': student.roll_number if student else "Unknown",
            'drive_id': app.drive_id,
            'job_title': app.placement_drive.job_title,
            'company_id': company.id if company else None,
            'company_name': company.company_name if company else 'Unknown Company',
            'status': app.status,
            'remark': app.remark,
            'applied_on': app.applied_on.isoformat() if app.applied_on else None,
            
            'interview_round': latest_interview.interview_round if latest_interview else None,
            'interview_mode': latest_interview.interview_mode if latest_interview else None,
            'interview_date': latest_interview.interview_date.strftime('%Y-%m-%d') if latest_interview and latest_interview.interview_date else None,
            'interview_time': latest_interview.interview_time.strftime('%H:%M') if latest_interview and latest_interview.interview_time else None,
            'meeting_link_or_venue': latest_interview.meeting_link_or_venue if latest_interview else None,
            
            # --- NEW: OFFER LETTER DATA ---
            'has_offer': True if offer else False,
            'offer_salary': offer.base_salary if offer else None,
            'offer_joining_date': offer.joining_date.isoformat() if offer and offer.joining_date else None,
            'offer_url': offer.offer_letter_url if offer else None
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
        data = request.get_json()
        drive_id = data.get('drive_id')
        
        drive = PlacementDrive.query.get(drive_id)
        
        # FIX: Allow students to apply to BOTH upcoming and ongoing drives
        if not drive or drive.status not in ['upcoming', 'ongoing']:
            return make_response(jsonify({'message': 'Drive is not active or does not exist.'}), 400)

        student_profile = current_user.student_profile
        
        # 1. ELIGIBILITY VALIDATION (With safe null checks)
        if drive.eligibility_cgpa:
            if student_profile.cgpa is None or student_profile.cgpa < drive.eligibility_cgpa:
                return make_response(jsonify({'message': 'You do not meet the minimum CGPA requirement.'}), 403)
            
        if drive.eligibility_branch:
            allowed_branches = [b.strip().lower() for b in drive.eligibility_branch.split(',')]
            if not student_profile.branch or student_profile.branch.lower() not in allowed_branches:
                return make_response(jsonify({'message': 'Your branch is not eligible for this drive.'}), 403)

        # 2. CREATE APPLICATION
        try:
            new_app = Application(
                student_id=student_profile.id,
                drive_id=drive.id,
                status='applied'
            )
            db.session.add(new_app)
            db.session.commit()
            return make_response(jsonify({'message': 'Applied successfully'}), 201)
            
        except IntegrityError:
            db.session.rollback()
            return make_response(jsonify({'message': 'You have already applied to this drive!'}), 409)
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

        # NEW: Advanced Analytics for Charts
        app_stats = {
            'applied': Application.query.filter_by(status='applied').count(),
            'shortlisted': Application.query.filter_by(status='shortlisted').count(),
            'waiting': Application.query.filter_by(status='waiting').count(),
            'selected': Application.query.filter_by(status='selected').count(),
            'rejected': Application.query.filter_by(status='rejected').count(),
        }
        total_offers = OfferLetter.query.count()

        return make_response(jsonify({
            'total_students': total_students,
            'total_approved_companies': total_companies,
            'total_drives': total_drives,
            'app_stats': app_stats,        # Sending the breakdown
            'total_offers': total_offers   # Sending total offers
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
            new_interview.interview_date = datetime.strptime(data['interview_date'], '%Y-%m-%d').date()

        if data.get('interview_time'):
            # CHANGED: Using '%H:%M' instead of '%H:%M:%S'
            new_interview.interview_time = datetime.strptime(data['interview_time'], '%H:%M').time()
        db.session.add(new_interview)
        db.session.commit()
        return make_response(jsonify({'message': 'Interview scheduled successfully', 'id': new_interview.id}), 201)

class TriggerCSVExportAPI(Resource):
    @roles_accepted('student')
    def post(self):
        # We import it INSIDE the function to completely prevent Circular Import crashes!
        from tasks import export_student_history_csv
        
        # Trigger the Celery Task asynchronously using .delay()
        export_student_history_csv.delay(
            student_user_id=current_user.id, 
            email_to_send_alert=current_user.email
        )
        
        return make_response(jsonify({'message': 'Export job has been triggered! You will receive an email alert once it is complete.'}), 200)
class CompanyInterviewsListAPI(Resource):
    @roles_accepted('company')
    def get(self):
        company_id = current_user.company_profile.id
        
        # Explicitly declare the joins to prevent SQLAlchemy confusion
        interviews = InterviewSchedule.query.join(
            Application, InterviewSchedule.application_id == Application.id
        ).join(
            PlacementDrive, Application.drive_id == PlacementDrive.id
        ).filter(
            PlacementDrive.company_id == company_id
        ).order_by(
            InterviewSchedule.interview_date.asc(), 
            InterviewSchedule.interview_time.asc()
        ).all()

        result = []
        for inv in interviews:
            app = inv.application
            
            # SAFELY fetch the related student and drive using their IDs!
            student = StudentProfile.query.get(app.student_id)
            drive = PlacementDrive.query.get(app.drive_id)
            
            result.append({
                'id': inv.id,
                'application_id': inv.application_id,
                'student_name': f"{student.first_name} {student.last_name}" if student else "Unknown",
                'job_title': drive.job_title if drive else "Unknown",
                'interview_round': inv.interview_round,
                'interview_mode': inv.interview_mode,
                'interview_date': inv.interview_date.strftime('%Y-%m-%d') if inv.interview_date else None,
                'interview_time': inv.interview_time.strftime('%H:%M') if inv.interview_time else None,
                'meeting_link_or_venue': inv.meeting_link_or_venue,
                'status': inv.status
            })
            
        return make_response(jsonify(result), 200)

class InterviewDetailAPI(Resource):
    @roles_accepted('company')
    def put(self, interview_id):
        inv = InterviewSchedule.query.get(interview_id)
        if not inv:
            return make_response(jsonify({'message': 'Interview not found'}), 404)
            
        # Security check: Does this company own this interview?
        if inv.application.placement_drive.company_id != current_user.company_profile.id:
            return make_response(jsonify({'message': 'Unauthorized'}), 403)

        data = request.get_json()
        
        try:
            if 'interview_date' in data and data['interview_date']:
                inv.interview_date = datetime.strptime(data['interview_date'], '%Y-%m-%d')
            if 'interview_time' in data and data['interview_time']:
                inv.interview_time = datetime.strptime(data['interview_time'], '%H:%M').time()
            if 'interview_mode' in data:
                inv.interview_mode = data['interview_mode']
            if 'meeting_link_or_venue' in data:
                inv.meeting_link_or_venue = data['meeting_link_or_venue']
            if 'status' in data:
                inv.status = data['status']

            db.session.commit()
            return make_response(jsonify({'message': 'Interview updated successfully'}), 200)
            
        except ValueError as e:
            return make_response(jsonify({'message': f'Time formatting error: {str(e)}'}), 400)


        
class OfferLetterAPI(Resource):
    @roles_accepted('company')
    def post(self, application_id):
        app = Application.query.get(application_id)
        if not app or app.placement_drive.company_id != current_user.company_profile.id:
            return make_response(jsonify({'message': 'Application not found or unauthorized'}), 404)

        # Ensure the student is actually selected before giving an offer!
        if app.status != 'selected':
            return make_response(jsonify({'message': 'You can only generate an offer letter for selected students.'}), 400)

        # Prevent duplicate offers
        if app.offer_letter:
            return make_response(jsonify({'message': 'An offer letter has already been generated for this student.'}), 400)

        data = request.get_json()
        
        try:
            new_offer = OfferLetter(
                application_id=app.id,
                base_salary=float(data.get('base_salary')),
                joining_date=datetime.strptime(data['joining_date'], '%Y-%m-%d').date(),
                
                # Fulfilling the "Dummy Offer Generator" requirement from the doc
                offer_letter_url=f"/dummy-pdfs/official_offer_{app.id}.pdf", 
                student_acceptance_status='pending'
            )
            db.session.add(new_offer)
            db.session.commit()
            return make_response(jsonify({'message': 'Offer Letter generated successfully!'}), 201)
        except Exception as e:
            return make_response(jsonify({'message': f'Error generating offer: {str(e)}'}), 400)