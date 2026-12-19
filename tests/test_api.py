"""
Comprehensive REST API Integration Test Suite for Janarthanan's Portfolio.
Tests all endpoints: Health, Authentication, Profile, Projects (CRUD),
Skills (CRUD), Education (CRUD), Contact Form, and Messages.
"""

import unittest
import json
from app import create_app
from models import db, AdminUser, Profile, Skill, Project, Education, ContactMessage


class PortfolioApiTestCase(unittest.TestCase):
    def setUp(self):
        """Set up in-memory test database and test client."""
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

        db.create_all()

        # Seed test admin
        self.admin = AdminUser(username='testadmin', email='test@janarthanan.dev')
        self.admin.set_password('AdminSecurePassword123!')
        db.session.add(self.admin)

        # Seed test profile
        self.profile = Profile(
            full_name='Janarthanan',
            headline='CSE Student | Aspiring Full Stack Developer',
            bio='Engineering student specializing in full stack web and ML.',
            career_objective='Innovating robust software solutions.',
            email='janarthanan.dev@gmail.com'
        )
        db.session.add(self.profile)

        # Seed test skill
        self.skill = Skill(name='Python', category='Backend', proficiency=90)
        db.session.add(self.skill)

        # Seed test project
        self.project = Project(
            title='AI Bone Fracture Detection',
            slug='ai-bone-fracture-detection',
            subtitle='Deep Learning CNN model',
            description='Automated fracture detection via CNNs.',
            technologies='Python, Flask, TensorFlow'
        )
        db.session.add(self.project)

        # Seed test education
        self.edu = Education(
            degree='B.E. Computer Science and Engineering',
            institution='Anna University Affiliated College',
            start_year='2022',
            end_year='2026'
        )
        db.session.add(self.edu)

        db.session.commit()

    def tearDown(self):
        """Clean up database after each test."""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    # ==========================================================================
    # 1. HEALTH CHECK TEST
    # ==========================================================================
    def test_health_endpoint(self):
        res = self.client.get('/api/health')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'healthy')

    # ==========================================================================
    # 2. CONTACT FORM API TESTS
    # ==========================================================================
    def test_contact_form_valid_submission(self):
        payload = {
            'name': 'Sarah Connor',
            'email': 'sarah@example.com',
            'subject': 'Internship Inquiry',
            'message': 'Hello Janarthanan, I would like to discuss an opportunity.'
        }
        res = self.client.post('/api/contact', json=payload)
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertEqual(data['status'], 'success')
        self.assertEqual(ContactMessage.query.count(), 1)

    def test_contact_form_invalid_email(self):
        payload = {
            'name': 'Bad Email User',
            'email': 'not-an-email',
            'subject': 'Inquiry',
            'message': 'Testing invalid email'
        }
        res = self.client.post('/api/contact', json=payload)
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertEqual(data['status'], 'error')

    def test_contact_form_missing_fields(self):
        payload = {'name': 'Missing fields'}
        res = self.client.post('/api/contact', json=payload)
        self.assertEqual(res.status_code, 400)

    # ==========================================================================
    # 3. AUTHENTICATION API TESTS
    # ==========================================================================
    def test_admin_login_success(self):
        res = self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'AdminSecurePassword123!'
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'success')

    def test_admin_login_failure(self):
        res = self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'WrongPassword999!'
        })
        self.assertEqual(res.status_code, 401)
        data = res.get_json()
        self.assertEqual(data['status'], 'error')

    def test_admin_updates_about_highlight_cards(self):
        self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'AdminSecurePassword123!'
        })
        dashboard = self.client.get('/admin/dashboard')
        self.assertEqual(dashboard.status_code, 200)
        dashboard_html = dashboard.get_data(as_text=True)
        self.assertIn('data-profile-highlight="ai-ml-focus"', dashboard_html)
        self.assertIn('data-profile-highlight="backend-precision"', dashboard_html)

        updates = (
            (
                'ai-ml-focus',
                'Applied AI Research',
                'Interpretable computer vision and predictive modeling.',
            ),
            (
                'backend-precision',
                'Reliable Backend Systems',
                'Production APIs backed by carefully modeled relational data.',
            ),
        )
        for card_id, title, description in updates:
            response = self.client.post(
                f'/admin/profile/highlights/{card_id}',
                json={'title': title, 'description': description},
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.get_json(), {'title': title, 'description': description})

        db.session.expire_all()
        profile = Profile.query.first()
        self.assertEqual(profile.ai_ml_focus_title, updates[0][1])
        self.assertEqual(profile.ai_ml_focus_description, updates[0][2])
        self.assertEqual(profile.backend_precision_title, updates[1][1])
        self.assertEqual(profile.backend_precision_description, updates[1][2])

        homepage = self.client.get('/').get_data(as_text=True)
        for _, title, description in updates:
            self.assertIn(title, homepage)
            self.assertIn(description, homepage)

    def test_about_highlight_update_rejects_empty_content(self):
        self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'AdminSecurePassword123!'
        })
        response = self.client.post(
            '/admin/profile/highlights/ai-ml-focus',
            json={'title': '  ', 'description': 'Description'},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Profile.query.first().ai_ml_focus_title, 'AI & ML Focus')

    def test_auth_me_unauthenticated(self):
        res = self.client.get('/api/auth/me')
        self.assertEqual(res.status_code, 401)

    def test_auth_me_authenticated(self):
        # Log in first
        self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'AdminSecurePassword123!'
        })
        res = self.client.get('/api/auth/me')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['data']['username'], 'testadmin')

    # ==========================================================================
    # 4. PROJECTS API TESTS
    # ==========================================================================
    def test_get_projects_list(self):
        res = self.client.get('/api/projects')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertGreaterEqual(len(data['data']), 1)

    def test_get_project_by_id(self):
        res = self.client.get(f'/api/projects/{self.project.id}')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['data']['title'], 'AI Bone Fracture Detection')

    def test_create_project_unauthorized(self):
        # Without admin session -> 401
        res = self.client.post('/api/projects', json={
            'title': 'New Cloud System',
            'description': 'Docker and Redis microservices.'
        })
        self.assertEqual(res.status_code, 401)

    def test_create_project_authorized(self):
        # Authenticate admin
        self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'AdminSecurePassword123!'
        })
        res = self.client.post('/api/projects', json={
            'title': 'New Cloud System',
            'description': 'Docker and Redis microservices.',
            'technologies': 'Docker, Redis, Flask'
        })
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertEqual(data['data']['title'], 'New Cloud System')
        self.assertIn('new-cloud-system', data['data']['slug'])

    def test_update_project(self):
        self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'AdminSecurePassword123!'
        })
        res = self.client.put(f'/api/projects/{self.project.id}', json={
            'title': 'Updated Fracture CNN Title'
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['data']['title'], 'Updated Fracture CNN Title')

    def test_delete_project(self):
        self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'AdminSecurePassword123!'
        })
        res = self.client.delete(f'/api/projects/{self.project.id}')
        self.assertEqual(res.status_code, 200)
        # Verify it's gone
        res_check = self.client.get(f'/api/projects/{self.project.id}')
        self.assertEqual(res_check.status_code, 404)

    # ==========================================================================
    # 5. SKILLS API TESTS
    # ==========================================================================
    def test_get_skills_list(self):
        res = self.client.get('/api/skills')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertGreaterEqual(len(data['data']), 1)

    def test_create_skill_authorized(self):
        self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'AdminSecurePassword123!'
        })
        res = self.client.post('/api/skills', json={
            'name': 'JavaScript',
            'category': 'Frontend',
            'proficiency': 85
        })
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertEqual(data['data']['name'], 'JavaScript')

    def test_create_skill_invalid_proficiency(self):
        self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'AdminSecurePassword123!'
        })
        res = self.client.post('/api/skills', json={
            'name': 'Kotlin',
            'proficiency': 150  # Out of range 0-100
        })
        self.assertEqual(res.status_code, 400)

    # ==========================================================================
    # 6. EDUCATION API TESTS
    # ==========================================================================
    def test_get_education_list(self):
        res = self.client.get('/api/education')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertGreaterEqual(len(data['data']), 1)

    def test_create_education_authorized(self):
        self.client.post('/api/auth/login', json={
            'username': 'testadmin',
            'password': 'AdminSecurePassword123!'
        })
        res = self.client.post('/api/education', json={
            'degree': 'HSC (Class XII)',
            'institution': 'State Board of Tamil Nadu',
            'start_year': '2020',
            'end_year': '2022'
        })
        self.assertEqual(res.status_code, 201)


if __name__ == '__main__':
    unittest.main()
