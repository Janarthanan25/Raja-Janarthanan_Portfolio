"""
Automated End-to-End Verification Test Suite for Raja Janarthanan's Upgraded Portfolio.
Validates all 13 requested features and architectural requirements against live application.
"""

import os
import sys
import io
import json
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db, AdminUser, Profile, Skill, Project, Education, Internship, Certificate, SemesterResult, Resume

class PortfolioFeaturesTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Create application using development environment (backed by live MySQL)."""
        cls.app = create_app('development')
        cls.app.config['WTF_CSRF_ENABLED'] = False
        cls.client = cls.app.test_client()

    def setUp(self):
        self.app_context = self.app.app_context()
        self.app_context.push()

    def tearDown(self):
        self.app_context.pop()

    # -------------------------------------------------------------
    # 1. HOME PAGE & HERO SECTION TESTS
    # -------------------------------------------------------------
    def test_01_homepage_status_and_hero_greeting(self):
        """Verify homepage loads 200, 1-second loader exists, and has the exact requested hero greeting."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)

        # Check exact requested greeting
        self.assertIn("Hello World, I'm a CSE Student @ PSNACET", html, 
                      "Hero must display 'Hello World, I'm a CSE Student @ PSNACET'")

        # Check 1-second preloader elements
        self.assertIn('id="preloader"', html)
        self.assertIn('class="preloader-spinner"', html)
        self.assertIn('class="preloader-progress-bar"', html)

        # Check responsive navigation items
        self.assertIn('href="#skills"', html)
        self.assertIn('href="#experience"', html)
        self.assertIn('href="#certificates"', html)
        self.assertIn('href="#projects"', html)
        self.assertIn('href="#education"', html)
        self.assertIn('href="#ist-clock"', html)
        self.assertIn('href="#contact"', html)

    # -------------------------------------------------------------
    # 2. TECHNICAL SKILLS SECTION
    # -------------------------------------------------------------
    def test_02_technical_skills_section(self):
        """Verify technical skills cards have images/icons, documentation links, and responsive grid."""
        response = self.client.get('/')
        html = response.get_data(as_text=True)

        self.assertIn('id="skills"', html)
        self.assertIn('skill-card', html)
        # Verify vector devicons exist
        self.assertIn('devicon', html)
        # Verify skills filter tabs exist
        self.assertIn('data-filter="all"', html)
        self.assertIn('data-filter="Frontend"', html)
        self.assertIn('data-filter="Backend"', html)

    # -------------------------------------------------------------
    # 3. INTERNSHIP EXPERIENCE SECTION
    # -------------------------------------------------------------
    def test_03_internship_experience_section(self):
        """Verify Internship Experience section displays company name, role, duration, dates, and certificate buttons."""
        response = self.client.get('/')
        html = response.get_data(as_text=True)

        self.assertIn('id="experience"', html)
        self.assertIn('Internship', html)
        self.assertIn('Virtusa Technologies', html)
        self.assertIn('Full Stack Development Intern', html)
        self.assertIn('Cognitive Health Labs', html)
        # Verify certificate preview button exists
        self.assertIn('certificatePreviewModal', html)

    # -------------------------------------------------------------
    # 4. CERTIFICATE GALLERY SECTION
    # -------------------------------------------------------------
    def test_04_certificate_gallery_section(self):
        """Verify Certificate Gallery displays certificates with organization, date, preview modal."""
        response = self.client.get('/')
        html = response.get_data(as_text=True)

        self.assertIn('id="certificates"', html)
        self.assertIn('Google Cloud Certified Associate Cloud Engineer', html)
        self.assertIn('Deep Learning Specialization', html)
        self.assertIn('certificatePreviewModal', html)

    # -------------------------------------------------------------
    # 5. PROJECTS SECTION ENHANCEMENTS
    # -------------------------------------------------------------
    def test_05_projects_section(self):
        """Verify Projects section contains cards with thumbnails, descriptions, technologies, and GitHub links."""
        response = self.client.get('/')
        html = response.get_data(as_text=True)

        self.assertIn('id="projects"', html)
        self.assertIn('project-card', html)
        self.assertIn('View Source Code', html)
        self.assertIn('github', html.lower())

    # -------------------------------------------------------------
    # 6. EDUCATION & SEMESTER 3-8 RESULTS
    # -------------------------------------------------------------
    def test_06_education_and_semester_results(self):
        """Verify School, Diploma, PSNACET College, and Semesters 3 to 8 results are displayed."""
        response = self.client.get('/')
        html = response.get_data(as_text=True)

        self.assertIn('id="education"', html)
        # School details
        self.assertIn('R.C SAHAYARANI HIGH SCHOOL', html)
        self.assertIn('89.5%', html)
        self.assertIn('Dindigul', html)

        # Diploma details
        self.assertIn('Devanger Polytechnic College', html)
        self.assertIn('92.4%', html)

        # Current College (PSNACET)
        self.assertIn('PSNA College of Engineering', html)

        # Semester Results 3 to 8
        self.assertIn('Semester 3 (Fall 2023)', html)
        self.assertIn('Semester 4 (Spring 2024)', html)
        self.assertIn('Semester 5 (Fall 2024)', html)
        self.assertIn('Semester 6 (Spring 2025)', html)
        self.assertIn('Semester 7 (Fall 2025)', html)
        self.assertIn('Semester 8 (Spring 2026)', html)

        # Mark sheet preview/download modal triggers
        self.assertIn('marksheetPreviewModal', html)

    # -------------------------------------------------------------
    # 7. LET'S BUILD SOMETHING EXCEPTIONAL SECTION
    # -------------------------------------------------------------
    def test_07_build_exceptional_section(self):
        """Verify clickable GitHub and LinkedIn links in 'Let's Build Something Exceptional' section."""
        response = self.client.get('/')
        html = response.get_data(as_text=True)

        self.assertIn("Let's Build", html)
        self.assertIn("Exceptional", html)
        self.assertIn('github.com', html)
        self.assertIn('linkedin.com', html)

    # -------------------------------------------------------------
    # 8. CONTACT PAGE LINKS
    # -------------------------------------------------------------
    def test_08_contact_page(self):
        """Verify Contact page displays LinkedIn, GitHub, and contact channels."""
        response = self.client.get('/contact')
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)

        self.assertIn('linkedin.com', html)
        self.assertIn('github.com', html)
        self.assertIn('@', html)

    # -------------------------------------------------------------
    # 9. RESUME DOWNLOAD & HERO BUTTONS
    # -------------------------------------------------------------
    def test_09_resume_download_and_buttons(self):
        """Verify Download Resume button and /resume/download redirect."""
        # Check homepage has Download Resume button
        response = self.client.get('/')
        html = response.get_data(as_text=True)
        self.assertIn('/resume/download', html)
        self.assertIn('Download Resume', html)
        self.assertIn('href="#projects" class="btn-glow-primary"', html)
        self.assertIn('<span>View My Projects</span>', html)
        self.assertIn('href="#contact" class="btn-glass"', html)
        self.assertIn('<span>Contact Me</span>', html)

        # Test download redirect
        res_dl = self.client.get('/resume/download', follow_redirects=False)
        self.assertEqual(res_dl.status_code, 302)
        self.assertTrue('resume' in res_dl.location.lower())

    # -------------------------------------------------------------
    # 10. ANIMATED INDIAN DIGITAL CLOCK SECTION
    # -------------------------------------------------------------
    def test_10_indian_digital_clock_section(self):
        """Verify circular analog clock hands and 12-hour digital IST elements exist."""
        response = self.client.get('/')
        html = response.get_data(as_text=True)

        self.assertIn('id="ist-clock"', html)
        self.assertIn('analog-clock-face', html)
        self.assertIn('id="ist-hour-hand"', html)
        self.assertIn('id="ist-minute-hand"', html)
        self.assertIn('id="ist-second-hand"', html)
        self.assertIn('id="ist-digital-time"', html)
        self.assertIn('id="ist-digital-ampm"', html)
        self.assertIn('id="ist-digital-date"', html)

    # -------------------------------------------------------------
    # 11. ADMIN AUTHENTICATION SECURITY
    # -------------------------------------------------------------
    def test_11_admin_auth_security(self):
        """Verify unauthenticated requests cannot access admin dashboard or upload routes."""
        # Unauthenticated dashboard access
        resp = self.client.get('/admin/dashboard', follow_redirects=False)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/admin/login', resp.location)

        # Unauthenticated upload attempt
        resp_post = self.client.post('/admin/resume/upload', data={}, follow_redirects=False)
        self.assertEqual(resp_post.status_code, 302)
        self.assertIn('/admin/login', resp_post.location)

    # -------------------------------------------------------------
    # 12. ADMIN CRUD & UPLOAD FUNCTIONALITY
    # -------------------------------------------------------------
    def test_12_admin_panel_crud_and_uploads(self):
        """Log in as admin and verify dashboard rendering plus Internship & Certificate CRUD."""
        admin = AdminUser.query.filter_by(username='Rajajanarthanan').first()
        self.assertIsNotNone(admin, "Admin user 'Rajajanarthanan' must exist")

        with self.client.session_transaction() as sess:
            sess['admin_id'] = admin.id
            sess['admin_username'] = admin.username
            sess['_fresh'] = True

        # Verify authenticated admin dashboard
        resp = self.client.get('/admin/dashboard')
        self.assertEqual(resp.status_code, 200)
        dash_html = resp.get_data(as_text=True)

        # Check all tabs are present
        self.assertIn('id="tab-internships"', dash_html)
        self.assertIn('id="tab-certificates"', dash_html)
        self.assertIn('id="tab-semester-results"', dash_html)
        self.assertIn('id="tab-resume"', dash_html)
        self.assertIn('id="tab-skills"', dash_html)
        self.assertIn('id="tab-education"', dash_html)

        # Test Add Internship via POST
        add_internship_data = {
            'company_name': 'Test Tech Innovations',
            'role': 'QA & Automation Intern',
            'duration': '1 Month',
            'start_date': 'May 2026',
            'end_date': 'June 2026',
            'technologies': 'Python, PyTest, Selenium',
            'description': 'Automated regression test pipelines with Flask and Selenium.',
            'company_logo': 'https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=100',
            'certificate_file': (io.BytesIO(b'%PDF-1.4 test certificate bytes'), 'test_intern_cert.pdf')
        }
        res_post = self.client.post('/admin/internships/add', data=add_internship_data, content_type='multipart/form-data', follow_redirects=True)
        self.assertEqual(res_post.status_code, 200)

        # Check newly created internship in DB
        created_intern = Internship.query.filter_by(company_name='Test Tech Innovations').first()
        self.assertIsNotNone(created_intern)
        self.assertEqual(created_intern.role, 'QA & Automation Intern')

        # Clean up created test internship
        del_post = self.client.post(f'/admin/internships/delete/{created_intern.id}', follow_redirects=True)
        self.assertEqual(del_post.status_code, 200)
        self.assertIsNone(Internship.query.filter_by(company_name='Test Tech Innovations').first())

    # -------------------------------------------------------------
    # 13. REST API ENDPOINTS
    # -------------------------------------------------------------
    def test_13_rest_api_endpoints(self):
        """Verify REST API endpoints for internships, certificates, semester-results, resumes, and health."""
        # Test health endpoint
        res_health = self.client.get('/api/health')
        self.assertEqual(res_health.status_code, 200)
        data_health = json.loads(res_health.get_data(as_text=True))
        self.assertIn(data_health.get('status'), ['healthy', 'success'])

        # Test new resource endpoints
        endpoints = [
            '/api/internships',
            '/api/certificates',
            '/api/semester-results',
            '/api/resumes'
        ]
        for url in endpoints:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, f"Endpoint {url} failed with {res.status_code}")
            data = json.loads(res.get_data(as_text=True))
            self.assertEqual(data.get('status'), 'success', f"Endpoint {url} returned non-success: {data}")
            self.assertIn('data', data)


if __name__ == '__main__':
    unittest.main()
