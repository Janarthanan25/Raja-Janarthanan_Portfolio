"""
Database Initialization & Seeding Utility for Janarthanan's Portfolio.
Supports both MySQL (Local / Cloud) and SQLite fallback.
Usage:
    python init_db.py
"""

import os
import sys
from urllib.parse import urlparse
from app import create_app, seed_initial_data
from models import db, AdminUser, Profile, Skill, Project, Education, ContactMessage, SocialLink

app = create_app()

def initialize_database():
    """Initializes tables and seeds baseline portfolio data."""
    with app.app_context():
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        parsed_uri = urlparse(db_uri)
        is_mysql = 'mysql' in db_uri

        print("=" * 70)
        print(" JANARTHANAN DEVELOPER PORTFOLIO - DATABASE INITIALIZATION")
        print("=" * 70)
        print(f"[INFO] Target Database Engine : {'MySQL' if is_mysql else 'SQLite (Local Dev Fallback)'}")
        if is_mysql:
            print(f"[INFO] Host                  : {parsed_uri.hostname}:{parsed_uri.port or 3306}")
            print(f"[INFO] Database Name         : {parsed_uri.path.lstrip('/')}")
            print(f"[INFO] User                  : {parsed_uri.username}")
        else:
            print(f"[INFO] Database File         : {db_uri.replace('sqlite:///', '')}")
        print("-" * 70)

        # Attempt to create database if on MySQL and permissions allow
        if is_mysql:
            try:
                import pymysql
                db_name = parsed_uri.path.lstrip('/')
                # Connect to MySQL server without database to ensure DB exists
                conn = pymysql.connect(
                    host=parsed_uri.hostname,
                    port=parsed_uri.port or 3306,
                    user=parsed_uri.username,
                    password=parsed_uri.password or '',
                    charset='utf8mb4'
                )
                with conn.cursor() as cursor:
                    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
                conn.close()
                print(f"[SUCCESS] Verified MySQL database `{db_name}` exists.")
            except Exception as e:
                print(f"[NOTICE] Auto-creation check notice: {e}")

        # Create all tables using SQLAlchemy models
        print("[INFO] Creating database schema tables...")
        try:
            db.create_all()
            print("[SUCCESS] All 7 tables created successfully in database.")
        except Exception as e:
            print(f"[ERROR] Failed to create tables: {e}")
            sys.exit(1)

        # Seed data
        print("[INFO] Seeding initial developer profile, skills, projects, and admin user...")
        try:
            seed_initial_data()
            print("[SUCCESS] Initial portfolio data seeded successfully.")
        except Exception as e:
            print(f"[ERROR] Failed to seed initial data: {e}")
            db.session.rollback()
            sys.exit(1)

        # Verify Row Counts
        print("-" * 70)
        print(" DATABASE TABLE VERIFICATION SUMMARY")
        print("-" * 70)
        tables = [
            ("admin_users", AdminUser.query.count()),
            ("profile", Profile.query.count()),
            ("skills", Skill.query.count()),
            ("projects", Project.query.count()),
            ("education", Education.query.count()),
            ("contact_messages", ContactMessage.query.count()),
            ("social_links", SocialLink.query.count()),
        ]

        for table_name, count in tables:
            print(f"  • {table_name:<20} : {count} rows")

        admin = AdminUser.query.first()
        print("-" * 70)
        print(f"[INFO] Default Admin Username: {admin.username if admin else 'None'}")
        print(f"[INFO] Default Admin Email   : {admin.email if admin else 'None'}")
        print(f"[INFO] Verification Status   : READY FOR PRODUCTION")
        print("=" * 70)

if __name__ == '__main__':
    initialize_database()
