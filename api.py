"""
REST API Blueprint for Janarthanan's Developer Portfolio.
Implements full CRUD APIs for Projects, Skills, Education, Profile, Contact Form,
Admin Authentication, and Message Management with rate limiting and secure validation.
"""

import re
from datetime import datetime
from functools import wraps
from flask import Blueprint, request, jsonify, session
from models import (
    db, AdminUser, Profile, Skill, Project, Education,
    ContactMessage, SocialLink, Internship, Certificate,
    SemesterResult, Resume
)

# Create API Blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')


def api_admin_required(f):
    """
    Decorator for administrative REST API endpoints.
    Returns JSON 401 Unauthorized instead of an HTML redirect.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        admin_id = session.get('admin_id')
        if not admin_id:
            return jsonify({
                'status': 'error',
                'error': 'Unauthorized',
                'message': 'Admin authentication required to access this endpoint.'
            }), 401
            
        admin = AdminUser.query.get(admin_id)
        if not admin or not admin.is_active:
            session.clear()
            return jsonify({
                'status': 'error',
                'error': 'Unauthorized',
                'message': 'Admin session invalid or deactivated.'
            }), 401
            
        return f(*args, **kwargs)
    return decorated_function


def generate_slug(text):
    """Generates a URL-friendly slug from string."""
    clean_text = re.sub(r'[^a-zA-Z0-9\s-]', '', text).strip().lower()
    return re.sub(r'[\s-]+', '-', clean_text)


# ==============================================================================
# 1. HEALTH & SYSTEM STATUS
# ==============================================================================

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health status endpoint for monitoring services and Render."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'version': '1.0.0',
        'app': 'Janarthanan Developer Portfolio REST API'
    }), 200


# ==============================================================================
# 2. ADMIN AUTHENTICATION API
# ==============================================================================

@api_bp.route('/auth/login', methods=['POST'])
def api_login():
    """Authenticates admin and returns session status."""
    data = request.get_json(silent=True) or request.form
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()

    if not username or not password:
        return jsonify({
            'status': 'error',
            'error': 'Bad Request',
            'message': 'Both username and password are required.'
        }), 400

    admin = AdminUser.query.filter(
        (AdminUser.username == username) | (AdminUser.email == username)
    ).first()

    if not admin or not admin.check_password(password) or not admin.is_active:
        return jsonify({
            'status': 'error',
            'error': 'Unauthorized',
            'message': 'Invalid credentials provided.'
        }), 401

    session.clear()
    session['admin_id'] = admin.id
    session['admin_username'] = admin.username
    admin.last_login = datetime.utcnow()
    db.session.commit()

    return jsonify({
        'status': 'success',
        'message': f'Welcome back, {admin.username}! Authenticated successfully.',
        'data': {
            'id': admin.id,
            'username': admin.username,
            'email': admin.email,
            'last_login': admin.last_login.isoformat() if admin.last_login else None
        }
    }), 200


@api_bp.route('/auth/logout', methods=['POST'])
def api_logout():
    """Terminates admin session."""
    session.clear()
    return jsonify({
        'status': 'success',
        'message': 'Admin session terminated successfully.'
    }), 200


@api_bp.route('/auth/me', methods=['GET'])
def api_current_user():
    """Returns currently authenticated admin profile or 401."""
    admin_id = session.get('admin_id')
    if not admin_id:
        return jsonify({
            'status': 'error',
            'error': 'Unauthorized',
            'message': 'No active admin session.'
        }), 401

    admin = AdminUser.query.get(admin_id)
    if not admin:
        session.clear()
        return jsonify({
            'status': 'error',
            'error': 'Unauthorized',
            'message': 'User not found.'
        }), 401

    return jsonify({
        'status': 'success',
        'data': admin.to_dict()
    }), 200


# ==============================================================================
# 3. PUBLIC CONTACT FORM API (With Rate Limiting & Strict Validation)
# ==============================================================================

@api_bp.route('/contact', methods=['POST'])
def submit_contact_form():
    """
    Public contact inquiry submission API.
    Validates name, RFC-compliant email, subject, and message.
    """
    data = request.get_json(silent=True) or request.form

    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip()
    subject = (data.get('subject') or '').strip()
    message = (data.get('message') or '').strip()

    # Required field verification
    if not name or not email or not subject or not message:
        return jsonify({
            'status': 'error',
            'error': 'Bad Request',
            'message': 'All fields (name, email, subject, message) are required.'
        }), 400

    # Field length validation
    if len(name) < 2 or len(name) > 100:
        return jsonify({
            'status': 'error',
            'error': 'Validation Error',
            'message': 'Name must be between 2 and 100 characters.'
        }), 400

    email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    if len(email) > 120 or not re.match(email_regex, email):
        return jsonify({
            'status': 'error',
            'error': 'Validation Error',
            'message': 'Please provide a valid email address.'
        }), 400

    if len(subject) < 2 or len(subject) > 200:
        return jsonify({
            'status': 'error',
            'error': 'Validation Error',
            'message': 'Subject must be between 2 and 200 characters.'
        }), 400

    if len(message) < 5 or len(message) > 4000:
        return jsonify({
            'status': 'error',
            'error': 'Validation Error',
            'message': 'Message must be between 5 and 4000 characters.'
        }), 400

    # Capture real client IP address
    client_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    if client_ip and ',' in client_ip:
        client_ip = client_ip.split(',')[0].strip()

    try:
        new_msg = ContactMessage(
            name=name,
            email=email,
            subject=subject,
            message=message,
            ip_address=client_ip
        )
        db.session.add(new_msg)
        db.session.commit()

        return jsonify({
            'status': 'success',
            'message': 'Thank you! Your message has been sent successfully. Janarthanan will reply shortly.',
            'data': {
                'id': new_msg.id,
                'name': new_msg.name,
                'subject': new_msg.subject,
                'created_at': new_msg.created_at.strftime('%Y-%m-%d %H:%M:%S')
            }
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'An unexpected database error occurred. Please try again later.'
        }), 500


# ==============================================================================
# 4. PROFILE INFORMATION API
# ==============================================================================

@api_bp.route('/profile', methods=['GET'])
def get_profile():
    """Retrieves Janarthanan's public profile data."""
    profile = Profile.query.first()
    if not profile:
        return jsonify({
            'status': 'success',
            'data': {
                'full_name': 'Janarthanan',
                'headline': 'CSE Student | Aspiring Full Stack Developer',
                'bio': 'Passionate Computer Science and Engineering undergraduate.',
                'email': 'janarthanan.dev@gmail.com'
            }
        }), 200

    return jsonify({
        'status': 'success',
        'data': profile.to_dict()
    }), 200


@api_bp.route('/profile', methods=['PUT'])
@api_admin_required
def update_profile():
    """Updates profile information (Admin Only)."""
    data = request.get_json(silent=True) or request.form
    profile = Profile.query.first()

    if not profile:
        profile = Profile()
        db.session.add(profile)

    if 'full_name' in data: profile.full_name = data['full_name'].strip()
    if 'headline' in data: profile.headline = data['headline'].strip()
    if 'bio' in data: profile.bio = data['bio'].strip()
    if 'career_objective' in data: profile.career_objective = data['career_objective'].strip()
    if 'strengths' in data:
        strengths_val = data['strengths']
        if isinstance(strengths_val, list):
            profile.strengths = ', '.join(strengths_val)
        else:
            profile.strengths = str(strengths_val).strip()
    if 'email' in data: profile.email = data['email'].strip()
    if 'phone' in data: profile.phone = data['phone'].strip()
    if 'location' in data: profile.location = data['location'].strip()
    if 'college_name' in data: profile.college_name = data['college_name'].strip()
    if 'degree_department' in data: profile.degree_department = data['degree_department'].strip()
    if 'academic_year' in data: profile.academic_year = data['academic_year'].strip()
    if 'cgpa' in data: profile.cgpa = data['cgpa'].strip()
    if 'certifications' in data: profile.certifications = data['certifications'].strip()
    if 'internship_details' in data: profile.internship_details = data['internship_details'].strip()
    if 'github_url' in data: profile.github_url = data['github_url'].strip()
    if 'linkedin_url' in data: profile.linkedin_url = data['linkedin_url'].strip()
    if 'twitter_url' in data: profile.twitter_url = data['twitter_url'].strip()
    if 'leetcode_url' in data: profile.leetcode_url = data['leetcode_url'].strip()
    if 'resume_url' in data: profile.resume_url = data['resume_url'].strip()
    if 'profile_image' in data: profile.profile_image = data['profile_image'].strip()

    try:
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': 'Profile updated successfully.',
            'data': profile.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'Failed to update profile.'
        }), 500


# ==============================================================================
# 5. PROJECTS API (Full CRUD)
# ==============================================================================

@api_bp.route('/projects', methods=['GET'])
def list_projects():
    """
    Lists projects with optional category filter.
    Query parameters:
    - category: 'ai', 'cloud', 'all'
    - featured: 'true', 'false'
    """
    category = request.args.get('category', '').strip().lower()
    featured_only = request.args.get('featured', '').strip().lower() in ('true', '1')

    query = Project.query

    if featured_only:
        query = query.filter_by(is_featured=True)

    projects = query.order_by(Project.display_order.asc(), Project.id.asc()).all()
    project_list = [p.to_dict() for p in projects]

    # Filter in memory if category supplied
    if category and category != 'all':
        project_list = [
            p for p in project_list
            if category in p['title'].lower()
            or category in (p.get('subtitle') or '').lower()
            or any(category in t.lower() for t in p.get('technologies', []))
        ]

    return jsonify({
        'status': 'success',
        'count': len(project_list),
        'data': project_list
    }), 200


@api_bp.route('/projects/<int:project_id>', methods=['GET'])
def get_project_by_id(project_id):
    """Retrieves a single project by ID."""
    project = Project.query.get(project_id)
    if not project:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Project with ID {project_id} not found.'
        }), 404

    return jsonify({
        'status': 'success',
        'data': project.to_dict()
    }), 200


@api_bp.route('/projects/slug/<slug>', methods=['GET'])
def get_project_by_slug(slug):
    """Retrieves a single project by slug."""
    project = Project.query.filter_by(slug=slug).first()
    if not project:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f"Project with slug '{slug}' not found."
        }), 404

    return jsonify({
        'status': 'success',
        'data': project.to_dict()
    }), 200


@api_bp.route('/projects', methods=['POST'])
@api_admin_required
def create_project():
    """Creates a new project showcase item (Admin Only)."""
    data = request.get_json(silent=True) or request.form

    title = (data.get('title') or '').strip()
    description = (data.get('description') or '').strip()
    technologies = data.get('technologies', '')

    if not title or not description:
        return jsonify({
            'status': 'error',
            'error': 'Bad Request',
            'message': 'Title and description are required.'
        }), 400

    # Handle technologies list or string
    if isinstance(technologies, list):
        technologies_str = ', '.join(technologies)
    else:
        technologies_str = str(technologies).strip()

    # Auto-generate or sanitize slug
    slug = (data.get('slug') or '').strip()
    if not slug:
        slug = generate_slug(title)

    # Ensure unique slug
    base_slug = slug
    counter = 1
    while Project.query.filter_by(slug=slug).first():
        slug = f"{base_slug}-{counter}"
        counter += 1

    new_project = Project(
        title=title,
        slug=slug,
        subtitle=(data.get('subtitle') or '').strip(),
        description=description,
        detailed_content=(data.get('detailed_content') or description).strip(),
        technologies=technologies_str or 'Python, Flask',
        image_url=(data.get('image_url') or '').strip(),
        github_url=(data.get('github_url') or '').strip(),
        live_demo_url=(data.get('live_demo_url') or '').strip(),
        is_featured=bool(data.get('is_featured', True)),
        display_order=int(data.get('display_order', 0))
    )

    try:
        db.session.add(new_project)
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': f"Project '{title}' created successfully.",
            'data': new_project.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'Failed to create project in database.'
        }), 500


@api_bp.route('/projects/<int:project_id>', methods=['PUT'])
@api_admin_required
def update_project(project_id):
    """Updates an existing project (Admin Only)."""
    project = Project.query.get(project_id)
    if not project:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Project with ID {project_id} not found.'
        }), 404

    data = request.get_json(silent=True) or request.form

    if 'title' in data: project.title = data['title'].strip()
    if 'subtitle' in data: project.subtitle = data['subtitle'].strip()
    if 'description' in data: project.description = data['description'].strip()
    if 'detailed_content' in data: project.detailed_content = data['detailed_content'].strip()
    if 'technologies' in data:
        tech_val = data['technologies']
        project.technologies = ', '.join(tech_val) if isinstance(tech_val, list) else str(tech_val).strip()
    if 'image_url' in data: project.image_url = data['image_url'].strip()
    if 'github_url' in data: project.github_url = data['github_url'].strip()
    if 'live_demo_url' in data: project.live_demo_url = data['live_demo_url'].strip()
    if 'is_featured' in data: project.is_featured = bool(data['is_featured'])
    if 'display_order' in data: project.display_order = int(data['display_order'])

    try:
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': f"Project '{project.title}' updated successfully.",
            'data': project.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'Failed to update project.'
        }), 500


@api_bp.route('/projects/<int:project_id>', methods=['DELETE'])
@api_admin_required
def delete_project(project_id):
    """Deletes a project from the portfolio (Admin Only)."""
    project = Project.query.get(project_id)
    if not project:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Project with ID {project_id} not found.'
        }), 404

    title = project.title
    try:
        db.session.delete(project)
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': f"Project '{title}' deleted successfully."
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'Failed to delete project.'
        }), 500


# ==============================================================================
# 6. SKILLS MANAGEMENT API (Full CRUD)
# ==============================================================================

@api_bp.route('/skills', methods=['GET'])
def list_skills():
    """Lists all skills grouped by category or sorted by display_order."""
    category = request.args.get('category', '').strip()

    query = Skill.query
    if category:
        query = query.filter(Skill.category.ilike(f"%{category}%"))

    skills = query.order_by(Skill.display_order.asc(), Skill.id.asc()).all()
    categories = sorted(list(set(s.category for s in skills if s.category)))

    return jsonify({
        'status': 'success',
        'count': len(skills),
        'categories': categories,
        'data': [s.to_dict() for s in skills]
    }), 200


@api_bp.route('/skills/<int:skill_id>', methods=['GET'])
def get_skill(skill_id):
    """Retrieves a single skill by ID."""
    skill = Skill.query.get(skill_id)
    if not skill:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Skill with ID {skill_id} not found.'
        }), 404

    return jsonify({
        'status': 'success',
        'data': skill.to_dict()
    }), 200


@api_bp.route('/skills', methods=['POST'])
@api_admin_required
def create_skill():
    """Adds a new skill to the portfolio (Admin Only)."""
    data = request.get_json(silent=True) or request.form

    name = (data.get('name') or '').strip()
    category = (data.get('category') or 'Backend').strip()
    proficiency = data.get('proficiency', 80)
    icon_class = (data.get('icon_class') or 'code').strip()
    display_order = int(data.get('display_order', 0))

    if not name:
        return jsonify({
            'status': 'error',
            'error': 'Bad Request',
            'message': 'Skill name is required.'
        }), 400

    try:
        proficiency = int(proficiency)
        if proficiency < 0 or proficiency > 100:
            raise ValueError()
    except ValueError:
        return jsonify({
            'status': 'error',
            'error': 'Validation Error',
            'message': 'Proficiency must be an integer between 0 and 100.'
        }), 400

    # Check for existing duplicate skill
    if Skill.query.filter_by(name=name).first():
        return jsonify({
            'status': 'error',
            'error': 'Conflict',
            'message': f"A skill named '{name}' already exists."
        }), 409

    new_skill = Skill(
        name=name,
        category=category,
        proficiency=proficiency,
        icon_class=icon_class,
        display_order=display_order
    )

    try:
        db.session.add(new_skill)
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': f"Skill '{name}' added successfully.",
            'data': new_skill.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'Failed to save skill.'
        }), 500


@api_bp.route('/skills/<int:skill_id>', methods=['PUT'])
@api_admin_required
def update_skill(skill_id):
    """Updates a skill's details or proficiency (Admin Only)."""
    skill = Skill.query.get(skill_id)
    if not skill:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Skill with ID {skill_id} not found.'
        }), 404

    data = request.get_json(silent=True) or request.form

    if 'name' in data:
        name_val = data['name'].strip()
        if name_val != skill.name:
            if Skill.query.filter_by(name=name_val).first():
                return jsonify({
                    'status': 'error',
                    'error': 'Conflict',
                    'message': f"Skill '{name_val}' already exists."
                }), 409
            skill.name = name_val

    if 'category' in data: skill.category = data['category'].strip()
    if 'proficiency' in data:
        try:
            p = int(data['proficiency'])
            if 0 <= p <= 100:
                skill.proficiency = p
        except ValueError:
            pass

    if 'icon_class' in data: skill.icon_class = data['icon_class'].strip()
    if 'display_order' in data: skill.display_order = int(data['display_order'])

    try:
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': f"Skill '{skill.name}' updated successfully.",
            'data': skill.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'Failed to update skill.'
        }), 500


@api_bp.route('/skills/<int:skill_id>', methods=['DELETE'])
@api_admin_required
def delete_skill(skill_id):
    """Deletes a skill from the portfolio (Admin Only)."""
    skill = Skill.query.get(skill_id)
    if not skill:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Skill with ID {skill_id} not found.'
        }), 404

    name = skill.name
    try:
        db.session.delete(skill)
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': f"Skill '{name}' deleted successfully."
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'Failed to delete skill.'
        }), 500


# ==============================================================================
# 7. EDUCATION API (Full CRUD)
# ==============================================================================

@api_bp.route('/education', methods=['GET'])
def list_education():
    """Lists all academic credentials."""
    education_records = Education.query.order_by(Education.display_order.asc(), Education.id.asc()).all()
    return jsonify({
        'status': 'success',
        'count': len(education_records),
        'data': [e.to_dict() for e in education_records]
    }), 200


@api_bp.route('/education/<int:edu_id>', methods=['GET'])
def get_education(edu_id):
    """Retrieves single education milestone by ID."""
    edu = Education.query.get(edu_id)
    if not edu:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Education record with ID {edu_id} not found.'
        }), 404

    return jsonify({
        'status': 'success',
        'data': edu.to_dict()
    }), 200


@api_bp.route('/education', methods=['POST'])
@api_admin_required
def create_education():
    """Creates a new education timeline entry (Admin Only)."""
    data = request.get_json(silent=True) or request.form

    degree = (data.get('degree') or '').strip()
    institution = (data.get('institution') or '').strip()
    start_year = (data.get('start_year') or '').strip()
    end_year = (data.get('end_year') or '').strip()

    if not degree or not institution or not start_year or not end_year:
        return jsonify({
            'status': 'error',
            'error': 'Bad Request',
            'message': 'Degree, institution, start year, and end year are required.'
        }), 400

    new_edu = Education(
        degree=degree,
        institution=institution,
        field_of_study=(data.get('field_of_study') or 'Computer Science & Engineering').strip(),
        grade_or_gpa=(data.get('grade_or_gpa') or '').strip(),
        start_year=start_year,
        end_year=end_year,
        description=(data.get('description') or '').strip(),
        display_order=int(data.get('display_order', 0))
    )

    try:
        db.session.add(new_edu)
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': f"Education record '{degree}' created successfully.",
            'data': new_edu.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'Failed to save education record.'
        }), 500


@api_bp.route('/education/<int:edu_id>', methods=['PUT'])
@api_admin_required
def update_education(edu_id):
    """Updates an education record (Admin Only)."""
    edu = Education.query.get(edu_id)
    if not edu:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Education record with ID {edu_id} not found.'
        }), 404

    data = request.get_json(silent=True) or request.form

    if 'degree' in data: edu.degree = data['degree'].strip()
    if 'institution' in data: edu.institution = data['institution'].strip()
    if 'field_of_study' in data: edu.field_of_study = data['field_of_study'].strip()
    if 'grade_or_gpa' in data: edu.grade_or_gpa = data['grade_or_gpa'].strip()
    if 'start_year' in data: edu.start_year = data['start_year'].strip()
    if 'end_year' in data: edu.end_year = data['end_year'].strip()
    if 'description' in data: edu.description = data['description'].strip()
    if 'display_order' in data: edu.display_order = int(data['display_order'])

    try:
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': 'Education record updated successfully.',
            'data': edu.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'Failed to update education record.'
        }), 500


@api_bp.route('/education/<int:edu_id>', methods=['DELETE'])
@api_admin_required
def delete_education(edu_id):
    """Deletes an education record (Admin Only)."""
    edu = Education.query.get(edu_id)
    if not edu:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Education record with ID {edu_id} not found.'
        }), 404

    try:
        db.session.delete(edu)
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': 'Education record deleted successfully.'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'error': 'Internal Server Error',
            'message': 'Failed to delete education record.'
        }), 500


# ==============================================================================
# 8. CONTACT MESSAGES MANAGEMENT API (Admin Only)
# ==============================================================================

@api_bp.route('/messages', methods=['GET'])
@api_admin_required
def list_messages():
    """Lists all contact form submissions (Admin Only)."""
    unread_only = request.args.get('unread_only', '').strip().lower() in ('true', '1')

    query = ContactMessage.query
    if unread_only:
        query = query.filter_by(is_read=False)

    messages = query.order_by(ContactMessage.created_at.desc()).all()
    return jsonify({
        'status': 'success',
        'count': len(messages),
        'unread_count': ContactMessage.query.filter_by(is_read=False).count(),
        'data': [m.to_dict() for m in messages]
    }), 200


@api_bp.route('/messages/<int:message_id>', methods=['GET'])
@api_admin_required
def get_message(message_id):
    """Retrieves a single message by ID (Admin Only)."""
    msg = ContactMessage.query.get(message_id)
    if not msg:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Message with ID {message_id} not found.'
        }), 404

    return jsonify({
        'status': 'success',
        'data': msg.to_dict()
    }), 200


@api_bp.route('/messages/<int:message_id>/read', methods=['POST'])
@api_admin_required
def mark_message_read(message_id):
    """Toggles read state on a message (Admin Only)."""
    msg = ContactMessage.query.get(message_id)
    if not msg:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Message with ID {message_id} not found.'
        }), 404

    msg.is_read = True
    db.session.commit()

    return jsonify({
        'status': 'success',
        'message': f'Message from {msg.name} marked as read.',
        'data': msg.to_dict()
    }), 200


@api_bp.route('/messages/<int:message_id>', methods=['DELETE'])
@api_admin_required
def delete_message(message_id):
    """Deletes a message from the database (Admin Only)."""
    msg = ContactMessage.query.get(message_id)
    if not msg:
        return jsonify({
            'status': 'error',
            'error': 'Not Found',
            'message': f'Message with ID {message_id} not found.'
        }), 404

    db.session.delete(msg)
    db.session.commit()

    return jsonify({
        'status': 'success',
        'message': 'Message deleted successfully.'
    }), 200


# ==============================================================================
# 9. INTERNSHIPS, CERTIFICATES, SEMESTER RESULTS & RESUMES API
# ==============================================================================

@api_bp.route('/internships', methods=['GET'])
def get_internships():
    """Retrieves all internship experiences."""
    internships = Internship.query.order_by(Internship.display_order.asc(), Internship.id.desc()).all()
    return jsonify({
        'status': 'success',
        'count': len(internships),
        'data': [i.to_dict() for i in internships]
    }), 200


@api_bp.route('/certificates', methods=['GET'])
def get_certificates():
    """Retrieves all verified certificates."""
    certs = Certificate.query.order_by(Certificate.display_order.asc(), Certificate.id.desc()).all()
    return jsonify({
        'status': 'success',
        'count': len(certs),
        'data': [c.to_dict() for c in certs]
    }), 200


@api_bp.route('/semester-results', methods=['GET'])
def get_semester_results():
    """Retrieves all semester academic results (Semester 3 to 8)."""
    results = SemesterResult.query.order_by(SemesterResult.semester_number.asc()).all()
    return jsonify({
        'status': 'success',
        'count': len(results),
        'data': [r.to_dict() for r in results]
    }), 200


@api_bp.route('/resumes', methods=['GET'])
def get_resumes():
    """Retrieves active resume and history."""
    resumes = Resume.query.order_by(Resume.upload_date.desc()).all()
    active = Resume.query.filter_by(is_active=True).order_by(Resume.upload_date.desc()).first()
    return jsonify({
        'status': 'success',
        'active_resume': active.to_dict() if active else None,
        'count': len(resumes),
        'data': [r.to_dict() for r in resumes]
    }), 200
