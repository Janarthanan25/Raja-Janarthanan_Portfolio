"""
SQLAlchemy Database Models for Janarthanan's Portfolio.
Defines tables for Admin Users, Profile, Skills, Projects, Education, Contact Messages, and Social Links.
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

# Initialize SQLAlchemy instance
db = SQLAlchemy()


class AdminUser(db.Model):
    """Admin User model for managing portfolio dashboard authentication."""
    __tablename__ = 'admin_users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)

    def set_password(self, password):
        """Hashes and sets the admin password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verifies given password against stored hash."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }

    def __repr__(self):
        return f"<AdminUser {self.username}>"


class Profile(db.Model):
    """Personal Profile details of Janarthanan."""
    __tablename__ = 'profile'

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False, default="RAJA JANARTHANAN A")
    headline = db.Column(db.String(200), nullable=False, default="CSE Student | Aspiring Full Stack Developer")
    bio = db.Column(db.Text, nullable=False)
    career_objective = db.Column(db.Text, nullable=False)
    strengths = db.Column(db.Text, nullable=True)  # Comma-separated or bullet points
    ai_ml_focus_title = db.Column(db.String(120), nullable=False, default="AI & ML Focus")
    ai_ml_focus_description = db.Column(
        db.String(2000), nullable=False,
        default="Convolutional models, predictive analytics & Grad-CAM."
    )
    backend_precision_title = db.Column(db.String(120), nullable=False, default="Backend Precision")
    backend_precision_description = db.Column(
        db.String(2000), nullable=False,
        default="REST APIs, MySQL relational schemas, and SQLAlchemy ORM."
    )
    
    # Academic & College fields
    college_name = db.Column(db.String(255), nullable=True, default="Anna University Affiliated Engineering College")
    degree_department = db.Column(db.String(255), nullable=True, default="B.E. Computer Science and Engineering")
    academic_year = db.Column(db.String(100), nullable=True, default="2022 - 2026")
    cgpa = db.Column(db.String(50), nullable=True, default="8.5+")
    
    # Professional Highlights
    certifications = db.Column(db.Text, nullable=True)
    internship_details = db.Column(db.Text, nullable=True)

    # Social Media Links
    github_url = db.Column(db.String(255), nullable=True, default="https://github.com/janarthanan")
    linkedin_url = db.Column(db.String(255), nullable=True, default="https://linkedin.com/in/janarthanan")
    twitter_url = db.Column(db.String(255), nullable=True)
    leetcode_url = db.Column(db.String(255), nullable=True)

    # Contact & Media
    email = db.Column(db.String(120), nullable=False, default="janarthanan.dev@gmail.com")
    phone = db.Column(db.String(30), nullable=True, default="+91 98765 43210")
    location = db.Column(db.String(150), nullable=True, default="Tamil Nadu, India")
    resume_url = db.Column(db.String(255), nullable=True, default="/static/uploads/resume.pdf")
    profile_image = db.Column(db.String(255), nullable=True, default="/static/uploads/profile.jpg")
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'full_name': self.full_name,
            'headline': self.headline,
            'bio': self.bio,
            'career_objective': self.career_objective,
            'ai_ml_focus_title': self.ai_ml_focus_title,
            'ai_ml_focus_description': self.ai_ml_focus_description,
            'backend_precision_title': self.backend_precision_title,
            'backend_precision_description': self.backend_precision_description,
            'strengths': [s.strip() for s in self.strengths.split(',')] if self.strengths else [],
            'college_name': self.college_name,
            'degree_department': self.degree_department,
            'academic_year': self.academic_year,
            'cgpa': self.cgpa,
            'certifications': self.certifications,
            'internship_details': self.internship_details,
            'github_url': self.github_url,
            'linkedin_url': self.linkedin_url,
            'twitter_url': self.twitter_url,
            'leetcode_url': self.leetcode_url,
            'email': self.email,
            'phone': self.phone,
            'location': self.location,
            'resume_url': self.resume_url,
            'profile_image': self.profile_image,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<Profile {self.full_name}>"


class Skill(db.Model):
    """Technical skills with category, proficiency percentage, image/icon, and display ordering."""
    __tablename__ = 'skills'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    category = db.Column(db.String(50), nullable=False, default='Backend')  # Frontend, Backend, AI/ML, Database, Tools, Languages
    proficiency = db.Column(db.Integer, nullable=False, default=80)  # 0 to 100
    icon_class = db.Column(db.String(80), nullable=True)  # Lucide icon name or devicon
    image_url = db.Column(db.String(255), nullable=True)  # Custom image / SVG badge
    docs_url = db.Column(db.String(255), nullable=True)  # Clickable documentation / learning link
    display_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'proficiency': self.proficiency,
            'icon_class': self.icon_class,
            'image_url': self.image_url,
            'docs_url': self.docs_url,
            'display_order': self.display_order
        }

    def __repr__(self):
        return f"<Skill {self.name} ({self.proficiency}%)>"


class Project(db.Model):
    """Portfolio projects showcase."""
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    slug = db.Column(db.String(180), unique=True, nullable=False)
    subtitle = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=False)
    detailed_content = db.Column(db.Text, nullable=True)
    technologies = db.Column(db.String(255), nullable=False)  # Comma-separated: "Python, Flask, TensorFlow, CNN"
    image_url = db.Column(db.String(255), nullable=True)
    github_url = db.Column(db.String(255), nullable=True)
    live_demo_url = db.Column(db.String(255), nullable=True)
    is_featured = db.Column(db.Boolean, default=True)
    display_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_tech_list(self):
        """Returns technologies as a clean Python list."""
        if not self.technologies:
            return []
        return [t.strip() for t in self.technologies.split(',') if t.strip()]

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'subtitle': self.subtitle,
            'description': self.description,
            'detailed_content': self.detailed_content,
            'technologies': self.get_tech_list(),
            'image_url': self.image_url,
            'github_url': self.github_url,
            'live_demo_url': self.live_demo_url,
            'is_featured': self.is_featured,
            'display_order': self.display_order,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f"<Project {self.title}>"


class Education(db.Model):
    """Academic qualifications and timeline (College, Diploma, School)."""
    __tablename__ = 'education'

    id = db.Column(db.Integer, primary_key=True)
    level = db.Column(db.String(50), nullable=False, default="college")  # 'college', 'diploma', 'school'
    degree = db.Column(db.String(150), nullable=False)  # e.g., B.E. Computer Science and Engineering / Diploma / SSLC / HSC
    institution = db.Column(db.String(200), nullable=False)  # College or School name
    field_of_study = db.Column(db.String(150), nullable=True, default="Computer Science & Engineering")
    grade_or_gpa = db.Column(db.String(50), nullable=True)  # CGPA or Percentage
    start_year = db.Column(db.String(20), nullable=False)
    end_year = db.Column(db.String(20), nullable=False)  # e.g., 2026 or Present
    district = db.Column(db.String(100), nullable=True)  # District
    location = db.Column(db.String(150), nullable=True)  # School/College location
    marks_percentage = db.Column(db.String(50), nullable=True)  # Marks / Percentage
    academic_year = db.Column(db.String(100), nullable=True)  # e.g. 2022 - 2026
    description = db.Column(db.Text, nullable=True)
    display_order = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            'id': self.id,
            'level': self.level,
            'degree': self.degree,
            'institution': self.institution,
            'field_of_study': self.field_of_study,
            'grade_or_gpa': self.grade_or_gpa,
            'start_year': self.start_year,
            'end_year': self.end_year,
            'district': self.district,
            'location': self.location,
            'marks_percentage': self.marks_percentage,
            'academic_year': self.academic_year,
            'description': self.description,
            'display_order': self.display_order
        }

    def __repr__(self):
        return f"<Education [{self.level}] {self.degree} - {self.institution}>"


class Internship(db.Model):
    """Internship work experience records."""
    __tablename__ = 'internships'

    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(150), nullable=False)
    duration = db.Column(db.String(100), nullable=True)  # e.g. "3 Months", "Jun 2024 - Aug 2024"
    start_date = db.Column(db.String(50), nullable=True)
    end_date = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=True)
    company_logo = db.Column(db.String(255), nullable=True)  # Logo image path/URL
    certificate_url = db.Column(db.String(255), nullable=True)  # Certificate PDF/image path
    technologies = db.Column(db.String(255), nullable=True)  # "Python, Flask, Docker"
    display_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_tech_list(self):
        if not self.technologies:
            return []
        return [t.strip() for t in self.technologies.split(',') if t.strip()]

    def to_dict(self):
        return {
            'id': self.id,
            'company_name': self.company_name,
            'role': self.role,
            'duration': self.duration,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'description': self.description,
            'company_logo': self.company_logo,
            'certificate_url': self.certificate_url,
            'technologies': self.get_tech_list(),
            'display_order': self.display_order,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f"<Internship {self.role} @ {self.company_name}>"


class Certificate(db.Model):
    """Professional certifications and verified credentials."""
    __tablename__ = 'certificates'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    issuing_organization = db.Column(db.String(200), nullable=False)
    issue_date = db.Column(db.String(100), nullable=True)
    description = db.Column(db.Text, nullable=True)
    credential_id = db.Column(db.String(150), nullable=True)
    credential_url = db.Column(db.String(255), nullable=True)
    file_url = db.Column(db.String(255), nullable=False)  # /static/uploads/cert_...
    file_type = db.Column(db.String(20), default='image')  # 'pdf' or 'image'
    display_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'issuing_organization': self.issuing_organization,
            'issue_date': self.issue_date,
            'description': self.description,
            'credential_id': self.credential_id,
            'credential_url': self.credential_url,
            'file_url': self.file_url,
            'file_type': self.file_type,
            'display_order': self.display_order,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f"<Certificate {self.title} - {self.issuing_organization}>"


class SemesterResult(db.Model):
    """Semester 3 to Semester 8 Academic Results & Mark Sheets."""
    __tablename__ = 'semester_results'

    id = db.Column(db.Integer, primary_key=True)
    semester_number = db.Column(db.Integer, nullable=False)  # 3, 4, 5, 6, 7, 8
    semester_name = db.Column(db.String(100), nullable=True)  # e.g., "Semester 3 (Fall 2023)"
    academic_year = db.Column(db.String(100), nullable=True)  # e.g., "2023 - 2024"
    gpa = db.Column(db.String(50), nullable=True)  # e.g. "8.80"
    cgpa = db.Column(db.String(50), nullable=True)  # e.g. "8.65"
    result_status = db.Column(db.String(50), default="PASS")  # PASS / Distinction / First Class
    total_credits = db.Column(db.String(50), nullable=True)
    marks_details = db.Column(db.Text, nullable=True)  # Subject breakdown or remarks
    marksheet_file = db.Column(db.String(255), nullable=True)  # /static/uploads/marksheet_...
    display_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'semester_number': self.semester_number,
            'semester_name': self.semester_name or f"Semester {self.semester_number}",
            'academic_year': self.academic_year,
            'gpa': self.gpa,
            'cgpa': self.cgpa,
            'result_status': self.result_status,
            'total_credits': self.total_credits,
            'marks_details': self.marks_details,
            'marksheet_file': self.marksheet_file,
            'display_order': self.display_order,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f"<SemesterResult Sem {self.semester_number}: CGPA {self.cgpa}>"


class Resume(db.Model):
    """Uploaded PDF Resumes managed via Admin Panel."""
    __tablename__ = 'resumes'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False, default="Janarthanan_Resume.pdf")
    file_url = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.String(50), nullable=True)
    notes = db.Column(db.String(255), nullable=True)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'file_url': self.file_url,
            'file_size': self.file_size,
            'notes': self.notes,
            'upload_date': self.upload_date.strftime('%Y-%m-%d %H:%M:%S') if self.upload_date else None,
            'is_active': self.is_active
        }

    def __repr__(self):
        return f"<Resume {self.title} (Active: {self.is_active})>"


class ContactMessage(db.Model):
    """Messages submitted through the public contact form."""
    __tablename__ = 'contact_messages'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    ip_address = db.Column(db.String(64), nullable=True)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'subject': self.subject,
            'message': self.message,
            'ip_address': self.ip_address,
            'is_read': self.is_read,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }

    def __repr__(self):
        return f"<ContactMessage from {self.name} ({self.email})>"


class SocialLink(db.Model):
    """Social links (GitHub, LinkedIn, Email, LeetCode, etc.)."""
    __tablename__ = 'social_links'

    id = db.Column(db.Integer, primary_key=True)
    platform = db.Column(db.String(60), nullable=False)  # GitHub, LinkedIn, Twitter/X, LeetCode, Email
    url = db.Column(db.String(255), nullable=False)
    icon_class = db.Column(db.String(60), nullable=False)  # lucide icon name (github, linkedin, mail, etc.)
    display_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'platform': self.platform,
            'url': self.url,
            'icon_class': self.icon_class,
            'display_order': self.display_order,
            'is_active': self.is_active
        }

    def __repr__(self):
        return f"<SocialLink {self.platform}: {self.url}>"
