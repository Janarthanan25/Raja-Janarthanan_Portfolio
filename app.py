"""
Janarthanan's Full Stack Developer Portfolio - Main Application Entry
Flask Application Factory, Route Definitions, REST Blueprint Registration & Admin Auth.
"""

import os
import time
from datetime import datetime
from functools import wraps
from flask import (
    Flask, render_template, jsonify, request, session,
    redirect, url_for, flash
)
from werkzeug.utils import secure_filename
from flask_migrate import Migrate
from config import config_by_name
from models import (
    db, AdminUser, Profile, Skill, Project,
    Education, ContactMessage, SocialLink,
    Internship, Certificate, SemesterResult, Resume
)
from api import api_bp

# Initialize Flask-Migrate
migrate = Migrate()


def login_required(f):
    """Decorator to protect administrative HTML routes with session authentication."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_id'):
            flash("Authentication required. Please sign in.", "error")
            return redirect(url_for('admin_login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def create_app(config_name=None):
    """Application factory for Janarthanan's Portfolio."""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))

    # Ensure instance and upload directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Register API Blueprint
    app.register_blueprint(api_bp)

    # Optional Flask-Limiter for IP-based rate limiting
    try:
        from flask_limiter import Limiter
        from flask_limiter.util import get_remote_address
        limiter = Limiter(
            key_func=get_remote_address,
            default_limits=["300 per day", "60 per hour"],
            storage_uri="memory://"
        )
        limiter.init_app(app)
        # Apply specific rate limit on contact submission
        limiter.limit("5 per 10 minutes")(app.view_functions['api.submit_contact_form'])
    except Exception:
        # Fallback if flask-limiter is not yet installed in local environment
        pass

    # Security HTTP headers
    @app.after_request
    def set_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        return response

    # Global Template Context Processor (Auto-injects profile and socials)
    @app.context_processor
    def inject_global_data():
        """Makes active profile and social links dynamically available across all templates."""
        try:
            p = Profile.query.first()
            s = SocialLink.query.filter_by(is_active=True).order_by(SocialLink.display_order.asc()).all()
            return dict(profile=p, socials=s)
        except Exception:
            return dict(profile=None, socials=[])

    # ==========================================================================
    # PUBLIC HTML ROUTES
    # ==========================================================================

    @app.route('/')
    def index():
        """Main portfolio landing page rendering all sections."""
        try:
            profile = Profile.query.first()
            skills = Skill.query.order_by(Skill.display_order.asc(), Skill.id.asc()).all()
            projects = Project.query.filter_by(is_featured=True).order_by(Project.display_order.asc()).all()
            education = Education.query.order_by(Education.display_order.asc(), Education.start_year.desc()).all()
            socials = SocialLink.query.filter_by(is_active=True).order_by(SocialLink.display_order.asc()).all()
            internships = Internship.query.order_by(Internship.display_order.asc(), Internship.id.desc()).all()
            certificates = Certificate.query.order_by(Certificate.display_order.asc(), Certificate.id.desc()).all()
            semester_results = SemesterResult.query.order_by(SemesterResult.semester_number.asc()).all()
            active_resume = Resume.query.filter_by(is_active=True).order_by(Resume.upload_date.desc()).first()

            return render_template(
                'index.html',
                profile=profile,
                skills=skills,
                projects=projects,
                education=education,
                socials=socials,
                internships=internships,
                certificates=certificates,
                semester_results=semester_results,
                active_resume=active_resume
            )
        except Exception:
            # Fallback if DB tables not yet created on first launch
            return render_template(
                'index.html',
                profile=None,
                skills=[],
                projects=[],
                education=[],
                socials=[],
                internships=[],
                certificates=[],
                semester_results=[],
                active_resume=None
            )

    @app.route('/resume/download')
    def download_resume():
        """Public endpoint to download the active PDF resume."""
        resume = Resume.query.filter_by(is_active=True).order_by(Resume.upload_date.desc()).first()
        if resume and resume.file_url:
            return redirect(resume.file_url)
        profile = Profile.query.first()
        if profile and profile.resume_url:
            return redirect(profile.resume_url)
        return redirect(url_for('static', filename='resume.pdf'))

    @app.route('/about')
    def about():
        """Dedicated About page view."""
        profile = Profile.query.first()
        return render_template('about.html', profile=profile)

    @app.route('/projects')
    def projects():
        """Dedicated Projects page view."""
        projects_list = Project.query.filter_by(is_featured=True).order_by(Project.display_order.asc()).all()
        return render_template('projects.html', projects=projects_list)

    @app.route('/contact')
    def contact():
        """Dedicated Contact page view."""
        profile = Profile.query.first()
        return render_template('contact.html', profile=profile)

    # ==========================================================================
    # ADMIN HTML VIEWS & ACCOUNT SETTINGS
    # ==========================================================================

    @app.route('/admin/login', methods=['GET', 'POST'])
    def admin_login():
        """Admin login handler with secure credential verification."""
        if session.get('admin_id'):
            return redirect(url_for('admin_dashboard'))

        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '').strip()

            if not username or not password:
                flash("Both username and password are required.", "error")
                return render_template('admin_login.html')

            admin = AdminUser.query.filter(
                (AdminUser.username == username) | (AdminUser.email == username)
            ).first()

            if admin and admin.check_password(password) and admin.is_active:
                session.clear()
                session['admin_id'] = admin.id
                session['admin_username'] = admin.username
                admin.last_login = datetime.utcnow()
                db.session.commit()

                flash("Welcome back, Janarthanan! Authenticated successfully.", "success")
                next_page = request.args.get('next')
                return redirect(next_page or url_for('admin_dashboard'))
            else:
                flash("Invalid username or password. Please try again.", "error")

        return render_template('admin_login.html')

    @app.route('/admin/logout')
    def admin_logout():
        """Terminates admin session securely."""
        session.clear()
        flash("You have been logged out securely.", "success")
        return redirect(url_for('admin_login'))

    @app.route('/admin/dashboard')
    @login_required
    def admin_dashboard():
        """Admin control panel overview with analytics, CRUD tables, and inbox."""
        from urllib.parse import urlparse
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        db_parsed = urlparse(db_uri)
        is_mysql = 'mysql' in db_uri

        db_info = {
            'engine': 'MySQL 8.4' if is_mysql else 'SQLite',
            'host': f"{db_parsed.hostname}:{db_parsed.port or 3306}" if is_mysql else 'Local File',
            'database': db_parsed.path.lstrip('/') if is_mysql else 'portfolio.db',
            'user': db_parsed.username or 'root',
            'status': 'Connected'
        }

        total_messages = ContactMessage.query.count()
        unread_count = ContactMessage.query.filter_by(is_read=False).count()
        total_projects = Project.query.count()
        featured_projects_count = Project.query.filter_by(is_featured=True).count()
        total_skills = Skill.query.count()
        total_education = Education.query.count()
        total_internships = Internship.query.count()
        total_certificates = Certificate.query.count()
        total_semester_results = SemesterResult.query.count()
        total_resumes = Resume.query.count()
        active_resume = Resume.query.filter_by(is_active=True).order_by(Resume.upload_date.desc()).first()

        recent_messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).limit(5).all()
        messages_list = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
        projects_list = Project.query.order_by(Project.display_order.asc(), Project.id.desc()).all()
        skills_list = Skill.query.order_by(Skill.category.asc(), Skill.display_order.asc()).all()
        education_list = Education.query.order_by(Education.display_order.asc(), Education.start_year.desc()).all()
        internships_list = Internship.query.order_by(Internship.display_order.asc(), Internship.id.desc()).all()
        certificates_list = Certificate.query.order_by(Certificate.display_order.asc(), Certificate.id.desc()).all()
        semester_results_list = SemesterResult.query.order_by(SemesterResult.semester_number.asc()).all()
        resumes_list = Resume.query.order_by(Resume.upload_date.desc()).all()
        categories = sorted(list(set(s.category for s in skills_list if s.category)))
        current_profile = Profile.query.first()

        return render_template(
            'admin_dashboard.html',
            profile=current_profile,
            total_messages=total_messages,
            unread_count=unread_count,
            total_projects=total_projects,
            featured_projects_count=featured_projects_count,
            total_skills=total_skills,
            total_education=total_education,
            total_internships=total_internships,
            total_certificates=total_certificates,
            total_semester_results=total_semester_results,
            total_resumes=total_resumes,
            active_resume=active_resume,
            skills_categories=categories,
            db_info=db_info,
            recent_messages=recent_messages,
            messages_list=messages_list,
            projects_list=projects_list,
            skills_list=skills_list,
            education_list=education_list,
            internships_list=internships_list,
            certificates_list=certificates_list,
            semester_results_list=semester_results_list,
            resumes_list=resumes_list
        )

    # --------------------------------------------------------------------------
    # ADMIN CRUD: PROJECTS
    # --------------------------------------------------------------------------
    @app.route('/admin/projects/add', methods=['POST'])
    @login_required
    def admin_add_project():
        import re
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()

        if not title or not description:
            flash("Project title and description are required.", "error")
            return redirect(url_for('admin_dashboard') + '#projects')

        slug = request.form.get('slug', '').strip()
        if not slug:
            clean = re.sub(r'[^a-zA-Z0-9\s-]', '', title).strip().lower()
            slug = re.sub(r'[\s-]+', '-', clean)

        base_slug = slug
        c = 1
        while Project.query.filter_by(slug=slug).first():
            slug = f"{base_slug}-{c}"
            c += 1

        new_proj = Project(
            title=title,
            slug=slug,
            subtitle=request.form.get('subtitle', '').strip(),
            description=description,
            detailed_content=request.form.get('detailed_content', description).strip(),
            technologies=request.form.get('technologies', 'Python, Flask').strip(),
            image_url=request.form.get('image_url', '').strip(),
            github_url=request.form.get('github_url', '').strip(),
            live_demo_url=request.form.get('live_demo_url', '').strip(),
            is_featured=bool(request.form.get('is_featured')),
            display_order=int(request.form.get('display_order', 0))
        )
        db.session.add(new_proj)
        db.session.commit()
        flash(f"Project '{title}' added successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#projects')

    @app.route('/admin/projects/edit/<int:project_id>', methods=['POST'])
    @login_required
    def admin_edit_project(project_id):
        proj = Project.query.get_or_404(project_id)
        proj.title = request.form.get('title', proj.title).strip()
        proj.subtitle = request.form.get('subtitle', '').strip()
        proj.description = request.form.get('description', proj.description).strip()
        proj.detailed_content = request.form.get('detailed_content', proj.detailed_content).strip()
        proj.technologies = request.form.get('technologies', proj.technologies).strip()
        proj.image_url = request.form.get('image_url', '').strip()
        proj.github_url = request.form.get('github_url', '').strip()
        proj.live_demo_url = request.form.get('live_demo_url', '').strip()
        proj.is_featured = bool(request.form.get('is_featured'))
        proj.display_order = int(request.form.get('display_order', proj.display_order))

        db.session.commit()
        flash(f"Project '{proj.title}' updated successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#projects')

    @app.route('/admin/projects/delete/<int:project_id>', methods=['POST'])
    @login_required
    def admin_delete_project(project_id):
        proj = Project.query.get_or_404(project_id)
        title = proj.title
        db.session.delete(proj)
        db.session.commit()
        flash(f"Project '{title}' removed from portfolio.", "success")
        return redirect(url_for('admin_dashboard') + '#projects')

    # --------------------------------------------------------------------------
    # ADMIN CRUD: SKILLS
    # --------------------------------------------------------------------------
    @app.route('/admin/skills/add', methods=['POST'])
    @login_required
    def admin_add_skill():
        name = request.form.get('name', '').strip()
        if not name:
            flash("Skill name is required.", "error")
            return redirect(url_for('admin_dashboard') + '#skills')

        if Skill.query.filter_by(name=name).first():
            flash(f"A skill named '{name}' already exists.", "error")
            return redirect(url_for('admin_dashboard') + '#skills')

        prof = int(request.form.get('proficiency', 80))
        new_skill = Skill(
            name=name,
            category=request.form.get('category', 'Backend').strip(),
            proficiency=min(100, max(0, prof)),
            icon_class=request.form.get('icon_class', 'code').strip(),
            image_url=request.form.get('image_url', '').strip() or None,
            docs_url=request.form.get('docs_url', '').strip() or None,
            display_order=int(request.form.get('display_order', 0))
        )
        db.session.add(new_skill)
        db.session.commit()
        flash(f"Skill '{name}' added successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#skills')

    @app.route('/admin/skills/edit/<int:skill_id>', methods=['POST'])
    @login_required
    def admin_edit_skill(skill_id):
        skill = Skill.query.get_or_404(skill_id)
        new_name = request.form.get('name', skill.name).strip()
        if new_name != skill.name:
            if Skill.query.filter_by(name=new_name).first():
                flash(f"Skill '{new_name}' already exists.", "error")
                return redirect(url_for('admin_dashboard') + '#skills')
            skill.name = new_name

        skill.category = request.form.get('category', skill.category).strip()
        prof = int(request.form.get('proficiency', skill.proficiency))
        skill.proficiency = min(100, max(0, prof))
        skill.icon_class = request.form.get('icon_class', skill.icon_class).strip()
        skill.image_url = request.form.get('image_url', '').strip() or None
        skill.docs_url = request.form.get('docs_url', '').strip() or None
        skill.display_order = int(request.form.get('display_order', skill.display_order))

        db.session.commit()
        flash(f"Skill '{skill.name}' updated successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#skills')

    @app.route('/admin/skills/delete/<int:skill_id>', methods=['POST'])
    @login_required
    def admin_delete_skill(skill_id):
        skill = Skill.query.get_or_404(skill_id)
        name = skill.name
        db.session.delete(skill)
        db.session.commit()
        flash(f"Skill '{name}' deleted.", "success")
        return redirect(url_for('admin_dashboard') + '#skills')

    # --------------------------------------------------------------------------
    # ADMIN CRUD: EDUCATION (COLLEGE, DIPLOMA, SCHOOL)
    # --------------------------------------------------------------------------
    @app.route('/admin/education/add', methods=['POST'])
    @login_required
    def admin_add_education():
        degree = request.form.get('degree', '').strip()
        institution = request.form.get('institution', '').strip()
        start_year = request.form.get('start_year', '').strip()
        end_year = request.form.get('end_year', '').strip()

        if not degree or not institution or not start_year or not end_year:
            flash("Degree, Institution, Start Year, and End Year are required.", "error")
            return redirect(url_for('admin_dashboard') + '#education')

        new_edu = Education(
            level=request.form.get('level', 'college').strip(),
            degree=degree,
            institution=institution,
            field_of_study=request.form.get('field_of_study', 'Computer Science & Engineering').strip(),
            grade_or_gpa=request.form.get('grade_or_gpa', '').strip(),
            start_year=start_year,
            end_year=end_year,
            district=request.form.get('district', '').strip(),
            location=request.form.get('location', '').strip(),
            marks_percentage=request.form.get('marks_percentage', '').strip(),
            academic_year=request.form.get('academic_year', '').strip(),
            description=request.form.get('description', '').strip(),
            display_order=int(request.form.get('display_order', 0))
        )
        db.session.add(new_edu)
        db.session.commit()
        flash(f"Education '{degree}' added successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#education')

    @app.route('/admin/education/edit/<int:edu_id>', methods=['POST'])
    @login_required
    def admin_edit_education(edu_id):
        edu = Education.query.get_or_404(edu_id)
        edu.level = request.form.get('level', edu.level or 'college').strip()
        edu.degree = request.form.get('degree', edu.degree).strip()
        edu.institution = request.form.get('institution', edu.institution).strip()
        edu.field_of_study = request.form.get('field_of_study', edu.field_of_study).strip()
        edu.grade_or_gpa = request.form.get('grade_or_gpa', edu.grade_or_gpa).strip()
        edu.start_year = request.form.get('start_year', edu.start_year).strip()
        edu.end_year = request.form.get('end_year', edu.end_year).strip()
        edu.district = request.form.get('district', edu.district or '').strip()
        edu.location = request.form.get('location', edu.location or '').strip()
        edu.marks_percentage = request.form.get('marks_percentage', edu.marks_percentage or '').strip()
        edu.academic_year = request.form.get('academic_year', edu.academic_year or '').strip()
        edu.description = request.form.get('description', edu.description).strip()
        edu.display_order = int(request.form.get('display_order', edu.display_order))

        db.session.commit()
        flash(f"Education '{edu.degree}' updated successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#education')

    @app.route('/admin/education/delete/<int:edu_id>', methods=['POST'])
    @login_required
    def admin_delete_education(edu_id):
        edu = Education.query.get_or_404(edu_id)
        deg = edu.degree
        db.session.delete(edu)
        db.session.commit()
        flash(f"Education record '{deg}' deleted.", "success")
        return redirect(url_for('admin_dashboard') + '#education')

    # Helper function for uploaded files
    def save_uploaded_file(file_storage, prefix="file", allowed_extensions=None):
        if not file_storage or file_storage.filename == '':
            return None
        if allowed_extensions is None:
            allowed_extensions = {'png', 'jpg', 'jpeg', 'webp', 'gif', 'pdf', 'svg'}
        ext = file_storage.filename.rsplit('.', 1)[-1].lower() if '.' in file_storage.filename else ''
        if ext not in allowed_extensions:
            return None
        filename = f"{prefix}_{int(time.time())}_{secure_filename(file_storage.filename)}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file_storage.save(filepath)
        return f"/static/uploads/{filename}"

    # --------------------------------------------------------------------------
    # ADMIN CRUD: INTERNSHIP EXPERIENCE
    # --------------------------------------------------------------------------
    @app.route('/admin/internships/add', methods=['POST'])
    @login_required
    def admin_add_internship():
        company_name = request.form.get('company_name', '').strip()
        role = request.form.get('role', '').strip()
        if not company_name or not role:
            flash("Company name and role are required.", "error")
            return redirect(url_for('admin_dashboard') + '#internships')

        logo_url = request.form.get('company_logo_url', '').strip()
        if 'company_logo' in request.files and request.files['company_logo'].filename != '':
            uploaded_logo = save_uploaded_file(request.files['company_logo'], prefix="logo", allowed_extensions={'png', 'jpg', 'jpeg', 'webp', 'svg'})
            if uploaded_logo:
                logo_url = uploaded_logo

        cert_url = request.form.get('certificate_url_input', '').strip()
        if 'certificate_file' in request.files and request.files['certificate_file'].filename != '':
            uploaded_cert = save_uploaded_file(request.files['certificate_file'], prefix="intern_cert", allowed_extensions={'pdf', 'png', 'jpg', 'jpeg', 'webp'})
            if uploaded_cert:
                cert_url = uploaded_cert

        internship = Internship(
            company_name=company_name,
            role=role,
            duration=request.form.get('duration', '').strip(),
            start_date=request.form.get('start_date', '').strip(),
            end_date=request.form.get('end_date', '').strip(),
            description=request.form.get('description', '').strip(),
            company_logo=logo_url or None,
            certificate_url=cert_url or None,
            technologies=request.form.get('technologies', '').strip(),
            display_order=int(request.form.get('display_order', 0))
        )
        db.session.add(internship)
        db.session.commit()
        flash(f"Internship at '{company_name}' added successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#internships')

    @app.route('/admin/internships/edit/<int:intern_id>', methods=['POST'])
    @login_required
    def admin_edit_internship(intern_id):
        internship = Internship.query.get_or_404(intern_id)
        internship.company_name = request.form.get('company_name', internship.company_name).strip()
        internship.role = request.form.get('role', internship.role).strip()
        internship.duration = request.form.get('duration', internship.duration).strip()
        internship.start_date = request.form.get('start_date', internship.start_date).strip()
        internship.end_date = request.form.get('end_date', internship.end_date).strip()
        internship.description = request.form.get('description', internship.description).strip()
        internship.technologies = request.form.get('technologies', internship.technologies).strip()
        internship.display_order = int(request.form.get('display_order', internship.display_order))

        if 'company_logo' in request.files and request.files['company_logo'].filename != '':
            uploaded_logo = save_uploaded_file(request.files['company_logo'], prefix="logo", allowed_extensions={'png', 'jpg', 'jpeg', 'webp', 'svg'})
            if uploaded_logo:
                internship.company_logo = uploaded_logo
        elif request.form.get('company_logo_url'):
            internship.company_logo = request.form.get('company_logo_url').strip()

        if 'certificate_file' in request.files and request.files['certificate_file'].filename != '':
            uploaded_cert = save_uploaded_file(request.files['certificate_file'], prefix="intern_cert", allowed_extensions={'pdf', 'png', 'jpg', 'jpeg', 'webp'})
            if uploaded_cert:
                internship.certificate_url = uploaded_cert
        elif request.form.get('certificate_url_input'):
            internship.certificate_url = request.form.get('certificate_url_input').strip()

        db.session.commit()
        flash(f"Internship at '{internship.company_name}' updated successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#internships')

    @app.route('/admin/internships/delete/<int:intern_id>', methods=['POST'])
    @login_required
    def admin_delete_internship(intern_id):
        internship = Internship.query.get_or_404(intern_id)
        comp = internship.company_name
        db.session.delete(internship)
        db.session.commit()
        flash(f"Internship at '{comp}' deleted.", "success")
        return redirect(url_for('admin_dashboard') + '#internships')

    # --------------------------------------------------------------------------
    # ADMIN CRUD: CERTIFICATES
    # --------------------------------------------------------------------------
    @app.route('/admin/certificates/add', methods=['POST'])
    @login_required
    def admin_add_certificate():
        title = request.form.get('title', '').strip()
        organization = request.form.get('issuing_organization', '').strip()
        if not title or not organization:
            flash("Certificate title and issuing organization are required.", "error")
            return redirect(url_for('admin_dashboard') + '#certificates')

        file_url = request.form.get('file_url_input', '').strip()
        file_type = 'image'
        if 'certificate_file' in request.files and request.files['certificate_file'].filename != '':
            file_storage = request.files['certificate_file']
            ext = file_storage.filename.rsplit('.', 1)[-1].lower() if '.' in file_storage.filename else ''
            file_type = 'pdf' if ext == 'pdf' else 'image'
            uploaded = save_uploaded_file(file_storage, prefix="cert", allowed_extensions={'pdf', 'png', 'jpg', 'jpeg', 'webp'})
            if uploaded:
                file_url = uploaded

        if not file_url:
            flash("Please upload a certificate document (PDF or image) or provide a URL.", "error")
            return redirect(url_for('admin_dashboard') + '#certificates')

        cert = Certificate(
            title=title,
            issuing_organization=organization,
            issue_date=request.form.get('issue_date', '').strip(),
            description=request.form.get('description', '').strip(),
            credential_id=request.form.get('credential_id', '').strip(),
            credential_url=request.form.get('credential_url', '').strip(),
            file_url=file_url,
            file_type=file_type,
            display_order=int(request.form.get('display_order', 0))
        )
        db.session.add(cert)
        db.session.commit()
        flash(f"Certificate '{title}' added successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#certificates')

    @app.route('/admin/certificates/edit/<int:cert_id>', methods=['POST'])
    @login_required
    def admin_edit_certificate(cert_id):
        cert = Certificate.query.get_or_404(cert_id)
        cert.title = request.form.get('title', cert.title).strip()
        cert.issuing_organization = request.form.get('issuing_organization', cert.issuing_organization).strip()
        cert.issue_date = request.form.get('issue_date', cert.issue_date).strip()
        cert.description = request.form.get('description', cert.description).strip()
        cert.credential_id = request.form.get('credential_id', cert.credential_id).strip()
        cert.credential_url = request.form.get('credential_url', cert.credential_url).strip()
        cert.display_order = int(request.form.get('display_order', cert.display_order))

        if 'certificate_file' in request.files and request.files['certificate_file'].filename != '':
            file_storage = request.files['certificate_file']
            ext = file_storage.filename.rsplit('.', 1)[-1].lower() if '.' in file_storage.filename else ''
            cert.file_type = 'pdf' if ext == 'pdf' else 'image'
            uploaded = save_uploaded_file(file_storage, prefix="cert", allowed_extensions={'pdf', 'png', 'jpg', 'jpeg', 'webp'})
            if uploaded:
                cert.file_url = uploaded
        elif request.form.get('file_url_input'):
            cert.file_url = request.form.get('file_url_input').strip()

        db.session.commit()
        flash(f"Certificate '{cert.title}' updated successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#certificates')

    @app.route('/admin/certificates/delete/<int:cert_id>', methods=['POST'])
    @login_required
    def admin_delete_certificate(cert_id):
        cert = Certificate.query.get_or_404(cert_id)
        title = cert.title
        db.session.delete(cert)
        db.session.commit()
        flash(f"Certificate '{title}' removed.", "success")
        return redirect(url_for('admin_dashboard') + '#certificates')

    # --------------------------------------------------------------------------
    # ADMIN CRUD: SEMESTER RESULTS (Semester 3 to Semester 8)
    # --------------------------------------------------------------------------
    @app.route('/admin/semester-results/add', methods=['POST'])
    @login_required
    def admin_add_semester_result():
        sem_num = int(request.form.get('semester_number', 3))
        sem_name = request.form.get('semester_name', f"Semester {sem_num}").strip()
        academic_year = request.form.get('academic_year', '').strip()
        cgpa = request.form.get('cgpa', '').strip()
        gpa = request.form.get('gpa', '').strip()
        result_status = request.form.get('result_status', 'PASS').strip()
        total_credits = request.form.get('total_credits', '').strip()
        marks_details = request.form.get('marks_details', '').strip()

        marksheet_file = request.form.get('marksheet_file_url', '').strip()
        if 'marksheet_file' in request.files and request.files['marksheet_file'].filename != '':
            uploaded = save_uploaded_file(request.files['marksheet_file'], prefix=f"sem{sem_num}", allowed_extensions={'pdf', 'png', 'jpg', 'jpeg', 'webp'})
            if uploaded:
                marksheet_file = uploaded

        res = SemesterResult(
            semester_number=sem_num,
            semester_name=sem_name,
            academic_year=academic_year,
            gpa=gpa,
            cgpa=cgpa,
            result_status=result_status,
            total_credits=total_credits,
            marks_details=marks_details,
            marksheet_file=marksheet_file or None,
            display_order=sem_num
        )
        db.session.add(res)
        db.session.commit()
        flash(f"Academic Result for Semester {sem_num} recorded successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#semester-results')

    @app.route('/admin/semester-results/edit/<int:sem_id>', methods=['POST'])
    @login_required
    def admin_edit_semester_result(sem_id):
        res = SemesterResult.query.get_or_404(sem_id)
        res.semester_number = int(request.form.get('semester_number', res.semester_number))
        res.semester_name = request.form.get('semester_name', res.semester_name).strip()
        res.academic_year = request.form.get('academic_year', res.academic_year).strip()
        res.gpa = request.form.get('gpa', res.gpa).strip()
        res.cgpa = request.form.get('cgpa', res.cgpa).strip()
        res.result_status = request.form.get('result_status', res.result_status).strip()
        res.total_credits = request.form.get('total_credits', res.total_credits).strip()
        res.marks_details = request.form.get('marks_details', res.marks_details).strip()

        if 'marksheet_file' in request.files and request.files['marksheet_file'].filename != '':
            uploaded = save_uploaded_file(request.files['marksheet_file'], prefix=f"sem{res.semester_number}", allowed_extensions={'pdf', 'png', 'jpg', 'jpeg', 'webp'})
            if uploaded:
                res.marksheet_file = uploaded
        elif request.form.get('marksheet_file_url'):
            res.marksheet_file = request.form.get('marksheet_file_url').strip()

        db.session.commit()
        flash(f"Semester {res.semester_number} result updated successfully!", "success")
        return redirect(url_for('admin_dashboard') + '#semester-results')

    @app.route('/admin/semester-results/delete/<int:sem_id>', methods=['POST'])
    @login_required
    def admin_delete_semester_result(sem_id):
        res = SemesterResult.query.get_or_404(sem_id)
        snum = res.semester_number
        db.session.delete(res)
        db.session.commit()
        flash(f"Semester {snum} result deleted.", "success")
        return redirect(url_for('admin_dashboard') + '#semester-results')

    # --------------------------------------------------------------------------
    # ADMIN RESUME MANAGEMENT
    # --------------------------------------------------------------------------
    @app.route('/admin/resume/upload', methods=['POST'])
    @login_required
    def admin_upload_resume():
        title = request.form.get('title', '').strip() or "Janarthanan_Resume.pdf"
        notes = request.form.get('notes', '').strip()

        if 'resume_file' not in request.files or request.files['resume_file'].filename == '':
            flash("Please choose a PDF file to upload as your resume.", "error")
            return redirect(url_for('admin_dashboard') + '#resume')

        file_storage = request.files['resume_file']
        ext = file_storage.filename.rsplit('.', 1)[-1].lower() if '.' in file_storage.filename else ''
        if ext != 'pdf':
            flash("Invalid resume format. Only PDF files are supported.", "error")
            return redirect(url_for('admin_dashboard') + '#resume')

        filename = f"resume_{int(time.time())}_{secure_filename(file_storage.filename)}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file_storage.save(filepath)
        size_bytes = os.path.getsize(filepath)
        size_str = f"{size_bytes // 1024} KB" if size_bytes < 1048576 else f"{size_bytes / 1048576:.1f} MB"
        file_url = f"/static/uploads/{filename}"

        Resume.query.update({Resume.is_active: False})

        new_resume = Resume(
            title=title,
            file_url=file_url,
            file_size=size_str,
            notes=notes,
            is_active=True
        )
        db.session.add(new_resume)

        profile = Profile.query.first()
        if profile:
            profile.resume_url = file_url

        db.session.commit()
        flash("New PDF resume uploaded and activated! Live website updated automatically.", "success")
        return redirect(url_for('admin_dashboard') + '#resume')

    @app.route('/admin/resume/activate/<int:resume_id>', methods=['POST'])
    @login_required
    def admin_activate_resume(resume_id):
        resume = Resume.query.get_or_404(resume_id)
        Resume.query.update({Resume.is_active: False})
        resume.is_active = True

        profile = Profile.query.first()
        if profile:
            profile.resume_url = resume.file_url

        db.session.commit()
        flash(f"Resume '{resume.title}' is now active on your portfolio.", "success")
        return redirect(url_for('admin_dashboard') + '#resume')

    @app.route('/admin/resume/delete/<int:resume_id>', methods=['POST'])
    @login_required
    def admin_delete_resume(resume_id):
        resume = Resume.query.get_or_404(resume_id)
        was_active = resume.is_active
        title = resume.title
        db.session.delete(resume)

        if was_active:
            next_res = Resume.query.order_by(Resume.upload_date.desc()).first()
            if next_res:
                next_res.is_active = True
                p = Profile.query.first()
                if p:
                    p.resume_url = next_res.file_url

        db.session.commit()
        flash(f"Resume '{title}' deleted.", "success")
        return redirect(url_for('admin_dashboard') + '#resume')

    # --------------------------------------------------------------------------
    # ADMIN: INBOX MANAGEMENT
    # --------------------------------------------------------------------------
    @app.route('/admin/messages/toggle-read/<int:message_id>', methods=['POST'])
    @login_required
    def admin_toggle_message_read(message_id):
        msg = ContactMessage.query.get_or_404(message_id)
        msg.is_read = not msg.is_read
        db.session.commit()
        status_text = "marked as read" if msg.is_read else "marked as unread"
        flash(f"Message from {msg.name} {status_text}.", "success")
        return redirect(url_for('admin_dashboard') + '#messages')

    @app.route('/admin/messages/delete/<int:message_id>', methods=['POST'])
    @login_required
    def admin_delete_message(message_id):
        msg = ContactMessage.query.get_or_404(message_id)
        db.session.delete(msg)
        db.session.commit()
        flash("Message removed from inbox.", "success")
        return redirect(url_for('admin_dashboard') + '#messages')

    @app.route('/admin/account-settings', methods=['POST'])
    @login_required
    def admin_account_settings():
        """
        Securely handles updating Admin username and password.
        Requirements:
        1. Verifies current password before applying changes.
        2. Allows username change with uniqueness validation.
        3. Allows password change with confirmation check and secure PBKDF2 hashing.
        4. Updates database cleanly and never leaks passwords.
        """
        admin = AdminUser.query.get(session['admin_id'])
        if not admin:
            session.clear()
            flash("Session expired or user not found. Please log in again.", "error")
            return redirect(url_for('admin_login'))

        current_password = request.form.get('current_password', '').strip()
        new_username = request.form.get('new_username', '').strip()
        new_password = request.form.get('new_password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        # Step 1: Verify current password
        if not current_password:
            flash("Current password is required to verify your identity.", "error")
            return redirect(url_for('admin_dashboard') + '#settings')

        if not admin.check_password(current_password):
            flash("Current password verification failed. No changes were made.", "error")
            return redirect(url_for('admin_dashboard') + '#settings')

        changes_made = []

        # Step 2: Handle Username change if provided
        if new_username and new_username != admin.username:
            if len(new_username) < 3 or len(new_username) > 50:
                flash("Username must be between 3 and 50 characters long.", "error")
                return redirect(url_for('admin_dashboard') + '#settings')

            existing = AdminUser.query.filter(AdminUser.username == new_username, AdminUser.id != admin.id).first()
            if existing:
                flash(f"The username '{new_username}' is already in use by another account.", "error")
                return redirect(url_for('admin_dashboard') + '#settings')

            admin.username = new_username
            session['admin_username'] = new_username
            changes_made.append("Username")

        # Step 3: Handle Password change if provided
        if new_password:
            if len(new_password) < 8:
                flash("New password must be at least 8 characters long.", "error")
                return redirect(url_for('admin_dashboard') + '#settings')

            if new_password != confirm_password:
                flash("New password and confirm password fields do not match.", "error")
                return redirect(url_for('admin_dashboard') + '#settings')

            admin.set_password(new_password)
            changes_made.append("Password")

        if not changes_made:
            flash("No changes were submitted.", "error")
            return redirect(url_for('admin_dashboard') + '#settings')

        try:
            db.session.commit()
            flash(f"Account updated successfully! ({', '.join(changes_made)} changed)", "success")
        except Exception:
            db.session.rollback()
            flash("Database error occurred while updating account settings.", "error")

        return redirect(url_for('admin_dashboard') + '#settings')

    # --------------------------------------------------------------------------
    # ADMIN PROFILE & PORTFOLIO SETTINGS
    # --------------------------------------------------------------------------
    @app.route('/admin/profile-settings')
    @login_required
    def admin_profile_settings():
        """Shortcut redirect to profile settings tab in dashboard."""
        return redirect(url_for('admin_dashboard') + '#profile')

    @app.route('/admin/profile/highlights/<card_id>', methods=['POST'])
    @login_required
    def admin_update_profile_highlight(card_id):
        """Update one About-section highlight card from the profile dashboard."""
        highlight_fields = {
            'ai-ml-focus': ('ai_ml_focus_title', 'ai_ml_focus_description'),
            'backend-precision': ('backend_precision_title', 'backend_precision_description'),
        }
        fields = highlight_fields.get(card_id)
        if not fields:
            return jsonify({'error': 'Unknown profile highlight card.'}), 404

        if not request.is_json:
            return jsonify({'error': 'Expected a JSON request.'}), 415

        payload = request.get_json()
        title = payload.get('title') if isinstance(payload, dict) else None
        description = payload.get('description') if isinstance(payload, dict) else None
        if not isinstance(title, str) or not isinstance(description, str):
            return jsonify({'error': 'Title and description are required.'}), 400

        title = title.strip()
        description = description.strip()
        if not title or not description:
            return jsonify({'error': 'Title and description cannot be empty.'}), 400
        if len(title) > 120 or len(description) > 2000:
            return jsonify({'error': 'Title must be 120 characters or fewer and description 2000 characters or fewer.'}), 400

        profile = Profile.query.first()
        if not profile:
            return jsonify({'error': 'Profile record not found.'}), 404

        setattr(profile, fields[0], title)
        setattr(profile, fields[1], description)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            app.logger.exception("Failed to update profile highlight card %s", card_id)
            return jsonify({'error': 'Could not save this highlight card. Please try again.'}), 500

        return jsonify({'title': title, 'description': description})

    @app.route('/admin/profile/update', methods=['POST'])
    @login_required
    def admin_update_profile():
        """
        Updates full portfolio profile settings in MySQL database.
        Handles text metadata, academics, certifications, internships, social links,
        and file uploads for Profile Photo and Resume PDF.
        """
        profile = Profile.query.first()
        if not profile:
            profile = Profile()
            db.session.add(profile)

        # 1. Personal & Brand Details
        full_name = request.form.get('full_name', '').strip()
        headline = request.form.get('headline', '').strip()
        bio = request.form.get('bio', '').strip()
        career_objective = request.form.get('career_objective', '').strip()
        strengths = request.form.get('strengths', '').strip()

        if full_name:
            profile.full_name = full_name
        if headline:
            profile.headline = headline
        if bio:
            profile.bio = bio
        if career_objective:
            profile.career_objective = career_objective
        if strengths:
            profile.strengths = strengths

        # 2. College & Academic Information
        college_name = request.form.get('college_name', '').strip()
        degree_department = request.form.get('degree_department', '').strip()
        academic_year = request.form.get('academic_year', '').strip()
        cgpa = request.form.get('cgpa', '').strip()

        if college_name:
            profile.college_name = college_name
        if degree_department:
            profile.degree_department = degree_department
        if academic_year:
            profile.academic_year = academic_year
        if cgpa:
            profile.cgpa = cgpa

        # 3. Professional Experience & Certifications
        certifications = request.form.get('certifications', '').strip()
        internship_details = request.form.get('internship_details', '').strip()

        profile.certifications = certifications
        profile.internship_details = internship_details

        # 4. Social Media Links
        github_url = request.form.get('github_url', '').strip()
        linkedin_url = request.form.get('linkedin_url', '').strip()
        twitter_url = request.form.get('twitter_url', '').strip()
        leetcode_url = request.form.get('leetcode_url', '').strip()

        if github_url:
            profile.github_url = github_url
        if linkedin_url:
            profile.linkedin_url = linkedin_url
        profile.twitter_url = twitter_url
        profile.leetcode_url = leetcode_url

        # 5. Contact Information
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        location = request.form.get('location', '').strip()

        if email:
            profile.email = email
        if phone:
            profile.phone = phone
        if location:
            profile.location = location

        # 6. File Uploads: Profile Photo
        if 'profile_photo' in request.files:
            photo_file = request.files['profile_photo']
            if photo_file and photo_file.filename != '':
                ext = photo_file.filename.rsplit('.', 1)[-1].lower() if '.' in photo_file.filename else ''
                if ext in {'png', 'jpg', 'jpeg', 'webp', 'gif'}:
                    filename = f"avatar_{int(time.time())}_{secure_filename(photo_file.filename)}"
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    photo_file.save(filepath)
                    profile.profile_image = f"/static/uploads/{filename}"
                else:
                    flash("Invalid image format. Allowed formats: PNG, JPG, JPEG, WEBP, GIF.", "error")
                    return redirect(url_for('admin_dashboard') + '#profile')
        elif request.form.get('profile_image_url', '').strip():
            profile.profile_image = request.form.get('profile_image_url').strip()

        # 7. File Uploads: Resume PDF
        if 'resume_file' in request.files:
            resume_file = request.files['resume_file']
            if resume_file and resume_file.filename != '':
                ext = resume_file.filename.rsplit('.', 1)[-1].lower() if '.' in resume_file.filename else ''
                if ext in {'pdf'}:
                    filename = f"resume_{int(time.time())}_{secure_filename(resume_file.filename)}"
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    resume_file.save(filepath)
                    profile.resume_url = f"/static/uploads/{filename}"
                else:
                    flash("Invalid resume format. Only PDF files are supported.", "error")
                    return redirect(url_for('admin_dashboard') + '#profile')
        elif request.form.get('resume_url', '').strip():
            profile.resume_url = request.form.get('resume_url').strip()

        # 8. Synchronize Education & SocialLink tables
        try:
            # Sync Primary Education Record
            if profile.college_name or profile.degree_department:
                edu = Education.query.first()
                if not edu:
                    edu = Education()
                    db.session.add(edu)
                edu.institution = profile.college_name or "College / University"
                edu.degree = profile.degree_department or "Bachelor of Engineering (B.E.)"
                edu.field_of_study = profile.degree_department or "Computer Science and Engineering"
                edu.grade_or_gpa = profile.cgpa or "8.5+"
                if profile.academic_year and '-' in profile.academic_year:
                    parts = profile.academic_year.split('-')
                    edu.start_year = parts[0].strip()
                    edu.end_year = parts[1].strip()
                elif profile.academic_year:
                    edu.start_year = profile.academic_year
                    edu.end_year = 'Present'

            # Sync Social Links
            social_map = [
                ('GitHub', profile.github_url, 'github', 1),
                ('LinkedIn', profile.linkedin_url, 'linkedin', 2),
                ('Twitter', profile.twitter_url, 'twitter', 3),
                ('LeetCode', profile.leetcode_url, 'code-2', 4),
            ]
            for platform, url, icon, order in social_map:
                if url:
                    link = SocialLink.query.filter_by(platform=platform).first()
                    if not link:
                        link = SocialLink(platform=platform, icon_class=icon, display_order=order, is_active=True)
                        db.session.add(link)
                    link.url = url
                    link.is_active = True

            db.session.commit()
            flash("Profile & Portfolio Settings updated successfully! All changes are live on the portfolio website.", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error saving profile settings: {str(e)}", "error")

        return redirect(url_for('admin_dashboard') + '#profile')

    # ==========================================================================
    # ERROR HANDLERS (JSON for /api/ & HTML for views)
    # ==========================================================================

    @app.errorhandler(400)
    def bad_request_error(error):
        if request.path.startswith('/api/'):
            return jsonify({'status': 'error', 'error': 'Bad Request', 'message': str(error)}), 400
        return render_template('base.html'), 400

    @app.errorhandler(401)
    def unauthorized_error(error):
        if request.path.startswith('/api/'):
            return jsonify({'status': 'error', 'error': 'Unauthorized', 'message': 'Admin authentication required.'}), 401
        return redirect(url_for('admin_login'))

    @app.errorhandler(403)
    def forbidden_error(error):
        if request.path.startswith('/api/'):
            return jsonify({'status': 'error', 'error': 'Forbidden', 'message': 'Access denied.'}), 403
        return render_template('base.html'), 403

    @app.errorhandler(404)
    def not_found_error(error):
        if request.path.startswith('/api/'):
            return jsonify({'status': 'error', 'error': 'Not Found', 'message': 'Resource not found.'}), 404
        return render_template('base.html'), 404

    @app.errorhandler(429)
    def ratelimit_error(error):
        if request.path.startswith('/api/'):
            return jsonify({
                'status': 'error',
                'error': 'Too Many Requests',
                'message': 'Rate limit exceeded. Please wait a few minutes before submitting again.'
            }), 429
        return render_template('base.html'), 429

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        if request.path.startswith('/api/'):
            return jsonify({'status': 'error', 'error': 'Internal Server Error', 'message': 'An unexpected server error occurred.'}), 500
        return render_template('base.html'), 500

    # ==========================================================================
    # DATABASE MANAGEMENT CLI COMMANDS
    # ==========================================================================

    @app.cli.command("init-db")
    def init_db_command():
        """Creates database schema tables and seeds initial developer data."""
        with app.app_context():
            db.create_all()
            seed_initial_data()
            print("[INFO] Database schema tables initialized and seeded successfully.")

    @app.cli.command("seed-db")
    def seed_db_command():
        """Seeds baseline developer records without modifying table schemas."""
        with app.app_context():
            seed_initial_data()
            print("[INFO] Portfolio baseline data verified and seeded.")

    @app.cli.command("test-db")
    def test_db_command():
        """Runs database connectivity and schema diagnostics."""
        from test_db_connection import run_diagnostics
        run_diagnostics()

    return app


def seed_initial_data():
    """Seeds baseline data for Janarthanan if tables are empty."""
    # Seed Profile
    if not Profile.query.first():
        profile = Profile(
            full_name="Janarthanan",
            headline="CSE Student | Aspiring Full Stack Developer",
            bio="Passionate Computer Science and Engineering student dedicated to building robust, scalable web architectures and intelligent AI-driven applications. Experienced with modern Python Flask backends, responsive dark-mode frontends, and machine learning pipelines.",
            career_objective="To engineer high-performance software solutions, bridge complex backend architectures with sleek user experiences, and continuously innovate in full stack web development and AI.",
            strengths="Full Stack Architecture, Machine Learning, Fast Learner, Clean Code Practices, Problem Solving",
            email="janarthanan.dev@gmail.com",
            phone="+91 98765 43210",
            location="Tamil Nadu, India",
            resume_url="/static/resume.pdf",
            profile_image="/static/images/profile.jpg"
        )
        db.session.add(profile)

    # Seed Admin User
    admin_user = os.getenv('ADMIN_USERNAME', 'admin')
    if not AdminUser.query.filter_by(username=admin_user).first():
        admin = AdminUser(
            username=admin_user,
            email=os.getenv('ADMIN_EMAIL', 'admin@janarthanan.dev')
        )
        admin.set_password(os.getenv('ADMIN_PASSWORD', 'AdminPass@2026!'))
        db.session.add(admin)

    # Seed Core Skills
    if Skill.query.count() == 0:
        default_skills = [
            Skill(name="Python", category="Programming Languages", proficiency=90, icon_class="terminal", display_order=1),
            Skill(name="Java", category="Programming Languages", proficiency=82, icon_class="code-2", display_order=2),
            Skill(name="JavaScript", category="Programming Languages", proficiency=85, icon_class="file-code", display_order=3),
            Skill(name="Flask", category="Backend", proficiency=88, icon_class="server", display_order=4),
            Skill(name="HTML5 & CSS3", category="Frontend", proficiency=92, icon_class="layout", display_order=5),
            Skill(name="Bootstrap 5", category="Frontend", proficiency=85, icon_class="palette", display_order=6),
            Skill(name="MySQL", category="Database", proficiency=84, icon_class="database", display_order=7),
            Skill(name="Machine Learning", category="AI/ML", proficiency=78, icon_class="cpu", display_order=8),
            Skill(name="Git and GitHub", category="Tools", proficiency=88, icon_class="git-branch", display_order=9),
        ]
        db.session.add_all(default_skills)

    # Seed Core Projects
    if Project.query.count() == 0:
        default_projects = [
            Project(
                title="AI-Based Bone Fracture Detection",
                slug="ai-bone-fracture-detection",
                subtitle="Deep Learning CNN model for rapid radiographic fracture identification",
                description="Advanced convolutional neural network pipeline trained on medical X-ray imaging datasets to automatically detect, localize, and classify bone fractures with high clinical diagnostic accuracy.",
                detailed_content="Built with Python, PyTorch/TensorFlow, OpenCV, and a Flask REST API microservice. Includes image preprocessing, Grad-CAM heatmap visualization for explainable AI, and instant diagnostic reporting.",
                technologies="Python, Flask, TensorFlow, OpenCV, Docker",
                image_url="/static/images/projects/bone_fracture.jpg",
                github_url="https://github.com/janarthanan/bone-fracture-detection",
                live_demo_url="https://fracture-detect-demo.onrender.com",
                is_featured=True,
                display_order=1
            ),
            Project(
                title="Healthcare Disease Prediction System",
                slug="healthcare-disease-prediction",
                subtitle="Multi-disease predictive analytics platform powered by ensemble ML algorithms",
                description="Comprehensive healthcare decision-support system analyzing patient vitals and biomedical parameters to predict risks of diabetes, cardio diseases, and kidney disorders with real-time risk gauges.",
                detailed_content="Features scikit-learn ensemble models (RandomForest, XGBoost), high-precision hyperparameter tuning, interactive risk visualizations, and secure patient report generation.",
                technologies="Python, Flask, Scikit-Learn, Pandas, Chart.js",
                image_url="/static/images/projects/healthcare_prediction.jpg",
                github_url="https://github.com/janarthanan/healthcare-disease-prediction",
                live_demo_url="https://health-predict-demo.onrender.com",
                is_featured=True,
                display_order=2
            ),
            Project(
                title="Cloud Computing & Distributed Microservice System",
                slug="cloud-computing-project",
                subtitle="High-availability cloud native architecture with containerized deployment",
                description="Scalable cloud computing platform showcasing container orchestration, automated load balancing, asynchronous task queuing, and distributed caching for resilient enterprise workloads.",
                detailed_content="Engineered utilizing Docker containerization, Redis in-memory cache, MySQL clustering, and CI/CD pipelines deploying directly to cloud platforms with Prometheus metric telemetry.",
                technologies="Docker, Python, Flask, Redis, MySQL, Nginx, AWS/Render",
                image_url="/static/images/projects/cloud_computing.jpg",
                github_url="https://github.com/janarthanan/cloud-computing-platform",
                live_demo_url="https://cloud-platform-demo.onrender.com",
                is_featured=True,
                display_order=3
            )
        ]
        db.session.add_all(default_projects)

    # Seed Education
    if Education.query.count() == 0:
        default_edu = [
            Education(
                degree="Bachelor of Engineering (B.E.)",
                institution="Anna University Affiliated Engineering College",
                field_of_study="Computer Science and Engineering",
                grade_or_gpa="8.5+ CGPA",
                start_year="2022",
                end_year="2026",
                description="Specializing in Advanced Data Structures, Operating Systems, Database Management Systems, Machine Learning, and Web Architecture.",
                display_order=1
            )
        ]
        db.session.add_all(default_edu)

    # Seed Social Links
    if SocialLink.query.count() == 0:
        default_socials = [
            SocialLink(platform="GitHub", url="https://github.com/janarthanan", icon_class="github", display_order=1),
            SocialLink(platform="LinkedIn", url="https://linkedin.com/in/janarthanan", icon_class="linkedin", display_order=2),
            SocialLink(platform="Email", url="mailto:janarthanan.dev@gmail.com", icon_class="mail", display_order=3),
            SocialLink(platform="LeetCode", url="https://leetcode.com/janarthanan", icon_class="code", display_order=4)
        ]
        db.session.add_all(default_socials)

    db.session.commit()


# Create application instance for WSGI servers
app = create_app()

def get_local_ip():
    """Detects computer's LAN / Wi-Fi IP address for mobile testing."""
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return '127.0.0.1'


def find_available_port(preferred_port=5000, max_attempts=10):
    """Finds an available TCP port starting from preferred_port."""
    import socket
    for p in range(preferred_port, preferred_port + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('0.0.0.0', p))
                return p
            except OSError:
                continue
    return preferred_port


if __name__ == '__main__':
    with app.app_context():
        try:
            db.create_all()
            seed_initial_data()
        except Exception as e:
            print(f"[WARNING] Database check notice: {e}")

    host = os.getenv('HOST', '0.0.0.0')
    preferred_port = int(os.getenv('PORT', 5000))
    port = find_available_port(preferred_port)
    local_ip = get_local_ip()

    print("=" * 70)
    print(" JANARTHANAN DEVELOPER PORTFOLIO - SERVER RUNNING (DESKTOP & MOBILE)")
    print("=" * 70)
    print(f"  * This Computer (PC)   : http://127.0.0.1:{port}/")
    print(f"  * Localhost Alias      : http://localhost:{port}/")
    print(f"  * MOBILE PHONE (Wi-Fi) : http://{local_ip}:{port}/")
    print(f"  * Admin Login          : http://{local_ip}:{port}/admin/login")
    print(f"  * Profile Settings     : http://{local_ip}:{port}/admin/profile-settings")
    if port != preferred_port:
        print(f"  [NOTICE] Port {preferred_port} was occupied; automatically switched to port {port}.")
    print("=" * 70)
    print("  HOW TO OPEN ON YOUR MOBILE PHONE:")
    print(f"  1. Ensure your phone and PC are connected to the SAME Wi-Fi.")
    print(f"  2. Do NOT type 'localhost' on your phone.")
    print(f"  3. Open Chrome/Safari on your phone and type: http://{local_ip}:{port}/")
    print("=" * 70)
    print(" Press CTRL+C to stop the development server.\n")

    app.run(host=host, port=port, debug=True)
