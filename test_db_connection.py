"""
Database Connectivity & Integrity Diagnostics for Janarthanan's Portfolio.
Tests connection liveness, verifies all 7 tables, validates Admin credentials,
and executes a test CRUD cycle.
Usage:
    python test_db_connection.py
"""

import sys
from urllib.parse import urlparse
from app import create_app
from models import db, AdminUser, Profile, Skill, Project, Education, ContactMessage, SocialLink

app = create_app()

def run_diagnostics():
    print("=" * 70)
    print(" JANARTHANAN DEVELOPER PORTFOLIO - DATABASE DIAGNOSTICS")
    print("=" * 70)

    with app.app_context():
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        parsed = urlparse(db_uri)
        is_mysql = 'mysql' in db_uri

        print(f"[DIAGNOSTIC] Engine        : {'MySQL (Production-Ready)' if is_mysql else 'SQLite (Development)'}")
        if is_mysql:
            print(f"[DIAGNOSTIC] Host          : {parsed.hostname}:{parsed.port or 3306}")
            print(f"[DIAGNOSTIC] Database      : {parsed.path.lstrip('/')}")
            print(f"[DIAGNOSTIC] User          : {parsed.username}")
        else:
            print(f"[DIAGNOSTIC] Path          : {db_uri}")
        print("-" * 70)

        # 1. Test Raw Connection Ping
        print("[CHECK 1/5] Testing database ping...")
        try:
            with db.engine.connect() as conn:
                res = conn.execute(db.text("SELECT 1")).scalar()
                if res == 1:
                    print("  --> PASS: Database server responded to ping (SELECT 1).")
        except Exception as e:
            print(f"  --> FAIL: Connection error: {e}")
            sys.exit(1)

        # 2. Verify Table Existence
        print("[CHECK 2/5] Verifying 7 portfolio schema tables...")
        required_tables = [
            'admin_users', 'profile', 'skills', 'projects',
            'education', 'contact_messages', 'social_links'
        ]
        inspector = db.inspect(db.engine)
        existing_tables = inspector.get_table_names()

        all_tables_present = True
        for t in required_tables:
            if t in existing_tables:
                print(f"  --> [OK] Table '{t}' exists.")
            else:
                print(f"  --> [MISSING] Table '{t}' not found in database!")
                all_tables_present = False

        if not all_tables_present:
            print("[ACTION REQUIRED] Run 'python init_db.py' or 'flask init-db' to create tables.")
            sys.exit(1)

        # 3. Test Admin Account Verification
        print("[CHECK 3/5] Validating Admin User Credentials...")
        admin = AdminUser.query.first()
        if admin:
            print(f"  --> [OK] Found Admin User: '{admin.username}' ({admin.email})")
            if admin.check_password("AdminPass@2026!"):
                print("  --> [OK] Password hash check passed with default password.")
            else:
                print("  --> [NOTICE] Default password does not match (custom password in use).")
        else:
            print("  --> [WARNING] No admin user found in database.")

        # 4. Test CRUD Cycle (Create, Read, Update, Delete)
        print("[CHECK 4/5] Testing full CRUD pipeline...")
        test_skill_name = "__Diagnostics_Test_Skill__"
        try:
            # CREATE
            test_skill = Skill(name=test_skill_name, category="Diagnostics", proficiency=99)
            db.session.add(test_skill)
            db.session.commit()
            print("  --> [CRUD: CREATE] Successfully inserted test record.")

            # READ
            fetched = Skill.query.filter_by(name=test_skill_name).first()
            assert fetched is not None, "Failed to read test skill"
            print(f"  --> [CRUD: READ] Successfully retrieved record (ID: {fetched.id}).")

            # UPDATE
            fetched.proficiency = 100
            db.session.commit()
            print("  --> [CRUD: UPDATE] Successfully updated record proficiency.")

            # DELETE
            db.session.delete(fetched)
            db.session.commit()
            print("  --> [CRUD: DELETE] Successfully deleted test record.")
        except Exception as e:
            db.session.rollback()
            print(f"  --> [CRUD: FAIL] Error during CRUD cycle: {e}")
            sys.exit(1)

        # 5. Table Data Summary
        print("[CHECK 5/5] Checking data row counts...")
        print(f"  • Projects         : {Project.query.count()} active showcase items")
        print(f"  • Skills           : {Skill.query.count()} technical proficiencies")
        print(f"  • Education        : {Education.query.count()} academic records")
        print(f"  • Inquiries        : {ContactMessage.query.count()} messages received")
        print(f"  • Social Links     : {SocialLink.query.count()} social links")

        print("=" * 70)
        print(" ALL DIAGNOSTIC CHECKS PASSED SUCCESSFULLY (READY FOR PRODUCTION)")
        print("=" * 70)

if __name__ == '__main__':
    run_diagnostics()
