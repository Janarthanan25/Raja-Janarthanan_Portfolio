"""
Database upgrade and sync script for Janarthanan's Portfolio.
Creates newly introduced tables and safely adds columns to existing MySQL tables.
"""

from app import app, db
from models import (
    AdminUser, Profile, Skill, Project, Education,
    ContactMessage, SocialLink, Internship, Certificate,
    SemesterResult, Resume
)
from sqlalchemy import inspect, text

def run_db_upgrade():
    with app.app_context():
        print("[1/4] Inspecting existing MySQL schema...")
        insp = inspect(db.engine)
        existing_tables = insp.get_table_names()
        print(f"      Existing tables: {existing_tables}")

        # 1. Create new tables
        print("[2/4] Creating newly registered models (db.create_all())...")
        db.create_all()
        print("      Schema tables ensured.")

        # 2. Add columns to 'skills' if missing
        skill_cols = [c['name'] for c in insp.get_columns('skills')]
        with db.engine.connect() as conn:
            profile_cols = [c['name'] for c in insp.get_columns('profile')]
            if 'ai_ml_focus_title' not in profile_cols:
                print("      Adding column 'ai_ml_focus_title' to 'profile'...")
                conn.execute(text("ALTER TABLE profile ADD COLUMN ai_ml_focus_title VARCHAR(120) NOT NULL DEFAULT 'AI & ML Focus'"))
                conn.commit()
            if 'ai_ml_focus_description' not in profile_cols:
                print("      Adding column 'ai_ml_focus_description' to 'profile'...")
                conn.execute(text("ALTER TABLE profile ADD COLUMN ai_ml_focus_description VARCHAR(2000) NOT NULL DEFAULT 'Convolutional models, predictive analytics & Grad-CAM.'"))
                conn.commit()
            if 'backend_precision_title' not in profile_cols:
                print("      Adding column 'backend_precision_title' to 'profile'...")
                conn.execute(text("ALTER TABLE profile ADD COLUMN backend_precision_title VARCHAR(120) NOT NULL DEFAULT 'Backend Precision'"))
                conn.commit()
            if 'backend_precision_description' not in profile_cols:
                print("      Adding column 'backend_precision_description' to 'profile'...")
                conn.execute(text("ALTER TABLE profile ADD COLUMN backend_precision_description VARCHAR(2000) NOT NULL DEFAULT 'REST APIs, MySQL relational schemas, and SQLAlchemy ORM.'"))
                conn.commit()

            if 'image_url' not in skill_cols:
                print("      Adding column 'image_url' to 'skills'...")
                conn.execute(text("ALTER TABLE skills ADD COLUMN image_url VARCHAR(255) NULL"))
                conn.commit()
            if 'docs_url' not in skill_cols:
                print("      Adding column 'docs_url' to 'skills'...")
                conn.execute(text("ALTER TABLE skills ADD COLUMN docs_url VARCHAR(255) NULL"))
                conn.commit()

            # 3. Add columns to 'education' if missing
            edu_cols = [c['name'] for c in insp.get_columns('education')]
            if 'level' not in edu_cols:
                print("      Adding column 'level' to 'education'...")
                conn.execute(text("ALTER TABLE education ADD COLUMN level VARCHAR(50) NOT NULL DEFAULT 'college'"))
                conn.commit()
            if 'district' not in edu_cols:
                print("      Adding column 'district' to 'education'...")
                conn.execute(text("ALTER TABLE education ADD COLUMN district VARCHAR(100) NULL"))
                conn.commit()
            if 'location' not in edu_cols:
                print("      Adding column 'location' to 'education'...")
                conn.execute(text("ALTER TABLE education ADD COLUMN location VARCHAR(150) NULL"))
                conn.commit()
            if 'marks_percentage' not in edu_cols:
                print("      Adding column 'marks_percentage' to 'education'...")
                conn.execute(text("ALTER TABLE education ADD COLUMN marks_percentage VARCHAR(50) NULL"))
                conn.commit()
            if 'academic_year' not in edu_cols:
                print("      Adding column 'academic_year' to 'education'...")
                conn.execute(text("ALTER TABLE education ADD COLUMN academic_year VARCHAR(100) NULL"))
                conn.commit()

        print("[3/4] Checking and populating baseline records...")

        # Update primary college record to explicitly denote PSNA CET
        college_edu = Education.query.filter_by(level='college').first()
        if college_edu:
            college_edu.institution = "PSNA College of Engineering & Technology (PSNACET)"
            college_edu.degree = "B.E. Computer Science and Engineering"
            college_edu.district = "Dindigul"
            college_edu.location = "Dindigul, Tamil Nadu"
            college_edu.academic_year = "2022 - 2026"
            college_edu.grade_or_gpa = "8.65 CGPA"
            college_edu.start_year = "2022"
            college_edu.end_year = "2026"
            college_edu.display_order = 1
        else:
            college_edu = Education(
                level='college',
                degree="B.E. Computer Science and Engineering",
                institution="PSNA College of Engineering & Technology (PSNACET)",
                field_of_study="Computer Science & Engineering",
                grade_or_gpa="8.65 CGPA",
                start_year="2022",
                end_year="2026",
                academic_year="2022 - 2026",
                district="Dindigul",
                location="Dindigul, Tamil Nadu",
                description="Specializing in Advanced Data Structures, Algorithms, Operating Systems, Machine Learning, and Web Architecture.",
                display_order=1
            )
            db.session.add(college_edu)

        # Seed Diploma Record if not exists
        if not Education.query.filter_by(level='diploma').first():
            diploma_edu = Education(
                level='diploma',
                degree="Diploma in Computer Engineering",
                institution="Government Polytechnic College",
                field_of_study="Computer Engineering",
                grade_or_gpa="92.4% / 9.2 CGPA",
                marks_percentage="92.4%",
                start_year="2020",
                end_year="2022",
                academic_year="2020 - 2022",
                district="Dindigul",
                location="Tamil Nadu, India",
                description="Core fundamentals of programming, C/C++, Java, computer hardware architectures, and computer networks.",
                display_order=2
            )
            db.session.add(diploma_edu)

        # Seed School Record if not exists
        if not Education.query.filter_by(level='school').first():
            school_edu = Education(
                level='school',
                degree="Higher Secondary Certificate (HSC) & SSLC",
                institution="St. Mary's Higher Secondary School",
                field_of_study="Computer Science & Mathematics",
                grade_or_gpa="89.5%",
                marks_percentage="89.5%",
                start_year="2018",
                end_year="2020",
                academic_year="2018 - 2020",
                district="Dindigul",
                location="Tamil Nadu, India",
                description="Major in Physics, Chemistry, Mathematics, and Computer Science with academic excellence distinctions.",
                display_order=3
            )
            db.session.add(school_edu)

        # Seed Semester 3 to 8 results if empty
        if SemesterResult.query.count() == 0:
            sem_data = [
                (3, "Semester 3 (Fall 2023)", "2023 - 2024", "8.75", "8.60", "PASS", "24", "Data Structures (O), Object-Oriented Programming (A+), Discrete Maths (A+)", "/static/uploads/sem3_sample.pdf", 1),
                (4, "Semester 4 (Spring 2024)", "2023 - 2024", "8.90", "8.70", "PASS", "23", "Database Management Systems (O), Operating Systems (A+), Design & Analysis of Algorithms (A+)", "/static/uploads/sem4_sample.pdf", 2),
                (5, "Semester 5 (Fall 2024)", "2024 - 2025", "8.85", "8.75", "PASS", "24", "Computer Networks (O), Theory of Computation (A+), Web Technology (O)", "/static/uploads/sem5_sample.pdf", 3),
                (6, "Semester 6 (Spring 2025)", "2024 - 2025", "8.95", "8.80", "PASS", "22", "Artificial Intelligence & ML (O), Compiler Design (A+), Cloud Computing (O)", "/static/uploads/sem6_sample.pdf", 4),
                (7, "Semester 7 (Fall 2025)", "2025 - 2026", "9.10", "8.85", "PASS", "20", "Cryptography & Network Security (O), Deep Learning (O), Capstone Project Phase-1 (O)", "/static/uploads/sem7_sample.pdf", 5),
                (8, "Semester 8 (Spring 2026)", "2025 - 2026", "9.20", "8.90", "PASS", "18", "Industrial Internship (O), Capstone Project Final Phase (O)", "/static/uploads/sem8_sample.pdf", 6),
            ]
            for num, name, yr, gpa, cgpa, stat, cred, details, mfile, order in sem_data:
                res = SemesterResult(
                    semester_number=num,
                    semester_name=name,
                    academic_year=yr,
                    gpa=gpa,
                    cgpa=cgpa,
                    result_status=stat,
                    total_credits=cred,
                    marks_details=details,
                    marksheet_file=mfile,
                    display_order=order
                )
                db.session.add(res)

        # Seed Internship experience if empty
        if Internship.query.count() == 0:
            internships_data = [
                (
                    "Virtusa Technologies",
                    "Full Stack Development Intern",
                    "3 Months",
                    "June 2025",
                    "August 2025",
                    "Architected RESTful microservices with Python Flask and MySQL. Implemented dynamic dashboard components and reduced API latency by 35% through query optimization and caching.",
                    "https://images.unsplash.com/photo-1542744094-3a31f272c490?auto=format&fit=crop&w=200&q=80",
                    "/static/uploads/internship_virtusa_cert.pdf",
                    "Python, Flask, MySQL, Redis, Docker, Git",
                    1
                ),
                (
                    "Cognitive Health Labs",
                    "AI & Machine Learning Intern",
                    "2 Months",
                    "January 2025",
                    "March 2025",
                    "Developed Convolutional Neural Network models for medical imaging diagnostic classification. Integrated Grad-CAM explainable AI visualizations with clinical radiology dashboards.",
                    "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?auto=format&fit=crop&w=200&q=80",
                    "/static/uploads/internship_health_cert.pdf",
                    "Python, TensorFlow, OpenCV, Scikit-Learn, Flask",
                    2
                )
            ]
            for comp, role, dur, sdate, edate, desc, logo, cert, tech, order in internships_data:
                db.session.add(Internship(
                    company_name=comp,
                    role=role,
                    duration=dur,
                    start_date=sdate,
                    end_date=edate,
                    description=desc,
                    company_logo=logo,
                    certificate_url=cert,
                    technologies=tech,
                    display_order=order
                ))

        # Seed Certificates if empty
        if Certificate.query.count() == 0:
            certs_data = [
                (
                    "Google Cloud Certified Associate Cloud Engineer",
                    "Google Cloud Platform",
                    "October 2025",
                    "Demonstrated foundational expertise in deploying enterprise workloads, configuring access security, and monitoring containerized cloud applications.",
                    "GCP-ACE-98241",
                    "https://cloud.google.com/certification",
                    "https://images.unsplash.com/photo-1607799279861-4dd421887fb3?auto=format&fit=crop&w=800&q=80",
                    "image",
                    1
                ),
                (
                    "Deep Learning Specialization",
                    "DeepLearning.AI / Coursera (Andrew Ng)",
                    "August 2025",
                    "Mastered neural network foundations, CNN architectures, hyperparameter tuning, structuring ML projects, and sequence models.",
                    "COURSERA-DL-77342",
                    "https://coursera.org/verify/specialization",
                    "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=800&q=80",
                    "image",
                    2
                ),
                (
                    "Python for Data Science and Machine Learning",
                    "Udemy / Jose Portilla",
                    "May 2024",
                    "Comprehensive training covering NumPy, Pandas, Matplotlib, Seaborn, Scikit-Learn, and real-world predictive modeling pipelines.",
                    "UC-PYDS-38914",
                    "https://udemy.com/certificate",
                    "https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&w=800&q=80",
                    "image",
                    3
                ),
                (
                    "Full Stack Web Development with Flask & Python",
                    "FreeCodeCamp & CS50",
                    "December 2024",
                    "Hands-on full stack web engineering covering relational schema design, REST API endpoints, JWT/Session authentication, and cloud deployment.",
                    "FCC-FSWD-19401",
                    "https://freecodecamp.org/certification",
                    "https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=800&q=80",
                    "image",
                    4
                )
            ]
            for title, org, idate, desc, cid, curl, furl, ftype, order in certs_data:
                db.session.add(Certificate(
                    title=title,
                    issuing_organization=org,
                    issue_date=idate,
                    description=desc,
                    credential_id=cid,
                    credential_url=curl,
                    file_url=furl,
                    file_type=ftype,
                    display_order=order
                ))

        # Seed Resume record if empty
        if Resume.query.count() == 0:
            db.session.add(Resume(
                title="Raja_Janarthanan_CSE_Resume.pdf",
                file_url="/static/resume.pdf",
                file_size="245 KB",
                notes="Primary engineering resume tailored for Full Stack & AI Software Engineer roles.",
                is_active=True
            ))

        # Update Profile college if needed
        prof = Profile.query.first()
        if prof:
            prof.college_name = "PSNA College of Engineering & Technology (PSNACET)"
            prof.degree_department = "B.E. Computer Science and Engineering"
            prof.resume_url = "/static/resume.pdf"

        # Update Skill icons/badges and links
        skill_links = {
            "Python": ("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg", "https://www.python.org/doc/"),
            "Java": ("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/java/java-original.svg", "https://docs.oracle.com/en/java/"),
            "JavaScript": ("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/javascript/javascript-original.svg", "https://developer.mozilla.org/en-US/docs/Web/JavaScript"),
            "Flask": ("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/flask/flask-original.svg", "https://flask.palletsprojects.com/"),
            "HTML5 & CSS3": ("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/html5/html5-original.svg", "https://developer.mozilla.org/en-US/docs/Web/HTML"),
            "Bootstrap 5": ("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/bootstrap/bootstrap-original.svg", "https://getbootstrap.com/docs/5.3/"),
            "MySQL": ("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/mysql/mysql-original.svg", "https://dev.mysql.com/doc/"),
            "Machine Learning": ("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/tensorflow/tensorflow-original.svg", "https://scikit-learn.org/stable/"),
            "Git and GitHub": ("https://cdn.jsdelivr.net/gh/devicons/devicon/icons/git/git-original.svg", "https://git-scm.com/doc")
        }
        for s in Skill.query.all():
            if s.name in skill_links:
                s.image_url = skill_links[s.name][0]
                s.docs_url = skill_links[s.name][1]

        db.session.commit()
        print("[4/4] Database sync and seeding completed successfully!")

if __name__ == '__main__':
    run_db_upgrade()
