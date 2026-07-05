from controllers.database import db
from flask_security import UserMixin, RoleMixin


class User(db.Model, UserMixin):
    
    id = db.Column(db.Integer, primary_key = True)
    email = db.Column(db.String(255), unique = True, nullable = False)
    password = db.Column(db.String(255), nullable = False)
    active = db.Column(db.Boolean(), default = True)
    
    fs_uniquifier = db.Column(db.String(255), unique = True, nullable = True)
    fs_token_uniquifier = db.Column(db.String(255), unique=True, nullable=True)

    roles = db.relationship('Role', secondary = 'user_roles')

    student_profile = db.relationship('StudentProfile', backref='user', uselist=False)
    company_profile = db.relationship('CompanyProfile', backref='user', uselist=False)


class Role(db.Model, RoleMixin):
    id = db.Column(db.Integer(), primary_key = True)
    name = db.Column(db.String(80), unique = True)
    description = db.Column(db.String(255))

class UserRoles(db.Model):
    id = db.Column(db.Integer(), primary_key = True)
    user_id = db.Column(db.Integer(), db.ForeignKey('user.id', ondelete='CASCADE'))
    role_id = db.Column(db.Integer(), db.ForeignKey('role.id', ondelete='CASCADE'))

class StudentProfile(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable = False)
    roll_number = db.Column(db.String(255), unique = True, nullable = False)
    first_name = db.Column(db.String(255), nullable = False)
    last_name = db.Column(db.String(255), nullable = False)
    date_of_birth = db.Column(db.Date, nullable = True)
    branch = db.Column(db.String(255), nullable = True)
    cgpa = db.Column(db.Float, nullable = True)
    passing_year = db.Column(db.Integer, nullable = True)
    resume_url = db.Column(db.String(255), nullable = True)
    placement_status = db.Column(db.String(255), nullable = True)
    is_blacklisted = db.Column(db.Boolean, default = False)
    created_at = db.Column(db.DateTime, default = db.func.current_timestamp())

    applications = db.relationship('Application', backref='student_profile', lazy=True, cascade="all, delete-orphan")

class CompanyProfile(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable = False)
    company_name = db.Column(db.String(255), unique = True, nullable = False)
    industry = db.Column(db.String(255), nullable = True)
    hr_contact_name = db.Column(db.String(255), nullable = True)
    hr_contact_email = db.Column(db.String(255), nullable = True)
    hr_contact_phone = db.Column(db.String(20), nullable = True)
    website = db.Column(db.String(255), nullable = True)
    company_description = db.Column(db.Text, nullable = True)
    approval_status = db.Column(db.Enum('pending', 'approved', 'rejected', 'blacklisted'), nullable = True)
    created_at = db.Column(db.DateTime, default = db.func.current_timestamp())

    applications = db.relationship(
        'Application',
        primaryjoin='CompanyProfile.id == PlacementDrive.company_id',
        secondary='placement_drive',
        secondaryjoin='PlacementDrive.id == Application.drive_id',
        viewonly=True,
        lazy=True,
    )

class PlacementDrive(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profile.id', ondelete='CASCADE'), nullable = False)
    drive_name = db.Column(db.String(255), nullable = False)
    job_title = db.Column(db.String(255), nullable = True)
    job_description = db.Column(db.Text, nullable = True)
    package_currency = db.Column(db.String(10), nullable = True) # Changed to String
    job_location = db.Column(db.String(255), nullable = True)
    salary_package = db.Column(db.Float, nullable = True)
    eligibility_branch = db.Column(db.Text, nullable = True)
    eligibility_cgpa = db.Column(db.Float, nullable = True)
    eligibility_passing_year = db.Column(db.Integer, nullable = True)
    date_of_drive = db.Column(db.DateTime, nullable = True)
    application_deadline = db.Column(db.DateTime, nullable = True)
    
    # NEW: Status field to handle "mark as complete" from wireframe
    status = db.Column(db.Enum('pending', 'upcoming', 'ongoing', 'completed', 'cancelled'), default='pending', nullable=False) 
    created_at = db.Column(db.DateTime, default = db.func.current_timestamp())
    applications = db.relationship('Application', backref='placement_drive', lazy=True, cascade="all, delete-orphan")

class Application(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    # REMOVED: unique=True from individual columns
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id', ondelete='CASCADE'), nullable = False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.id', ondelete='CASCADE'), nullable = False)
    
    # UPDATED: Enums match the wireframe UI
    status = db.Column(db.Enum('applied', 'shortlisted', 'waiting', 'selected', 'rejected'), default='applied', nullable = False)
    
    # NEW: Matches the "Remark" column in Student Dashboard wireframe
    remark = db.Column(db.String(255), nullable = True) 
    applied_on = db.Column(db.DateTime, default = db.func.current_timestamp())

    # NEW: Composite unique constraint to prevent duplicate applications to the same drive
    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='_student_drive_uc'),
    )

    interview_schedules = db.relationship('InterviewSchedule', backref='application', lazy=True, cascade="all, delete-orphan")
    offer_letter = db.relationship('OfferLetter', backref='application', uselist=False, cascade="all, delete-orphan")

class InterviewSchedule(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    # REMOVED: unique=True so a single application can have multiple interview rounds
    application_id = db.Column(db.Integer, db.ForeignKey('application.id', ondelete='CASCADE'), nullable = False)
    interview_round = db.Column(db.Integer, nullable = False)
    interview_date = db.Column(db.DateTime, nullable = False)
    interview_time = db.Column(db.Time, nullable = False)
    interview_mode = db.Column(db.Enum('online', 'offline', 'in-person'), nullable = False) # Added 'in-person' per wireframe
    meeting_link_or_venue = db.Column(db.String(255), nullable = True)
    status = db.Column(db.Enum('scheduled', 'completed', 'cancelled'), nullable = False)
    created_at = db.Column(db.DateTime, default = db.func.current_timestamp())
class OfferLetter(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    application_id = db.Column(db.Integer, db.ForeignKey('application.id', ondelete='CASCADE'), nullable = False, unique = True)
    base_salary = db.Column(db.Float, nullable = False)
    joining_date = db.Column(db.Date, nullable = False)
    offer_letter_url = db.Column(db.String(255), nullable = False)
    student_acceptance_status = db.Column(db.Enum('pending', 'accepted', 'rejected'), nullable = False)
    created_at = db.Column(db.DateTime, default = db.func.current_timestamp())

class NotificationLog(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable = False)
    title = db.Column(db.String(255), nullable = False)
    message = db.Column(db.Text, nullable = False)
    type = db.Column(db.Enum('reminder', 'alert', 'system'), nullable = False)
    is_read = db.Column(db.Boolean, default = False)
    created_at = db.Column(db.DateTime, default = db.func.current_timestamp())

class SystemReport(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    report_month = db.Column(db.String(7), nullable = False)  # Format: YYYY-MM
    total_drives = db.Column(db.Integer, nullable = False)
    total_applications = db.Column(db.Integer, nullable = False)
    total_selected_students = db.Column(db.Integer, nullable = False)
    report_file_url = db.Column(db.String(255), nullable = False)
    created_at = db.Column(db.DateTime, default = db.func.current_timestamp())