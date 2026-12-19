# MySQL Database Integration & Migration Guide

This guide provides instructions to connect Janarthanan's Full Stack Developer Portfolio to either a **Local MySQL Database** (MySQL Server, XAMPP, MySQL Workbench) or a **Cloud-Hosted MySQL Database** (Aiven, Railway, AWS RDS).

---

## ðŸ“‹ Database Architecture & Tables

The database utilizes **UTF8MB4** (full 4-byte unicode with emoji and international character support) and InnoDB storage engine with the following 7 tables:

| Table | Purpose | Primary Fields |
| :--- | :--- | :--- |
| `admin_users` | Admin accounts & credentials | `id`, `username`, `email`, `password_hash`, `is_active`, `last_login` |
| `profile` | Janarthanan's bio, headline, & details | `id`, `full_name`, `headline`, `bio`, `career_objective`, `email`, `phone`, `location` |
| `skills` | Technical skills with percentage ratings | `id`, `name`, `category`, `proficiency`, `icon_class`, `display_order` |
| `projects` | Portfolio showcases with tech stack | `id`, `title`, `slug`, `subtitle`, `description`, `technologies`, `github_url`, `live_demo_url` |
| `education` | Academic history milestones | `id`, `degree`, `institution`, `field_of_study`, `start_year`, `end_year` |
| `contact_messages` | Inquiries submitted via portfolio | `id`, `name`, `email`, `subject`, `message`, `ip_address`, `is_read`, `created_at` |
| `social_links` | Professional profiles | `id`, `platform`, `url`, `icon_class`, `display_order`, `is_active` |

---

## ðŸ’» Option 1: Local MySQL Setup (Recommended for Local Dev)

### Step 1: Ensure MySQL Server is Running
- If using **MySQL Installer / Server**: Open Windows Services (`services.msc`) and ensure `MySQL80` (or similar) is **Running**.
- If using **XAMPP**: Open XAMPP Control Panel and click **Start** next to MySQL.

### Step 2: Create Database
Open your MySQL terminal or Command Prompt:

```bash
mysql -u root -p
```
*(Enter your MySQL root password when prompted)*

Run the SQL command to create the database:
```sql
CREATE DATABASE IF NOT EXISTS `janarthanan_portfolio`
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
EXIT;
```

*(Alternatively, you can import [`schema.sql`](schema.sql) directly via:)*
```bash
mysql -u root -p janarthanan_portfolio < schema.sql
mysql -u root -p janarthanan_portfolio < seed.sql
```

### Step 3: Configure `.env`
Open `.env` in the project root and configure your MySQL settings:

```env
# Enable MySQL connection
USE_MYSQL=True

# Local MySQL credentials
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=CHANGE_THIS_PASSWORD
DB_NAME=janarthanan_portfolio
DB_SSL=False

# Leave DATABASE_URL empty when using the individual DB_* settings above
DATABASE_URL=
```

---

## â˜ï¸ Option 2: Cloud MySQL Setup (Aiven / Railway / AWS)

Cloud MySQL databases require SSL connection encryption and provide a single connection URI.

### Step 1: Create a Free MySQL Service
1. Sign up on [Aiven.io](https://aiven.io) or [Railway.app](https://railway.app).
2. Create a **MySQL 8.0** database instance.
3. Once running, copy the **Service URI** or **Database URL**.

### Step 2: Configure `.env`
Set `DATABASE_URL` in `.env`:

```env
# Enable MySQL connection
USE_MYSQL=True

# Paste your Cloud MySQL connection URI (Example for Aiven / Railway):
DATABASE_URL=YOUR_AIVEN_DATABASE_CONNECTION_URL
```

---

## ðŸš€ Step 4: Run Database Initialization & Migration

Once your `.env` is configured for either Local or Cloud MySQL, execute the automated initialization script:

```bash
# 1. Initialize tables and seed default portfolio data
python init_db.py
```

For an existing database, apply additive schema updates with:
```bash
python upgrade_db.py
```

Or using Flask CLI commands:
```bash
flask init-db
```

Or using Flask-Migrate (Alembic):
```bash
flask db upgrade
flask seed-db
```

---

## ðŸ” Step 5: Test Database Connectivity & Integrity

Run the diagnostic utility script:

```bash
python test_db_connection.py
```

**Expected Diagnostic Output:**
```text
======================================================================
 JANARTHANAN DEVELOPER PORTFOLIO - DATABASE DIAGNOSTICS
======================================================================
[DIAGNOSTIC] Engine        : MySQL (Production-Ready)
[DIAGNOSTIC] Host          : localhost:3306
[DIAGNOSTIC] Database      : janarthanan_portfolio
[DIAGNOSTIC] User          : root
----------------------------------------------------------------------
[CHECK 1/5] Testing database ping...
  --> PASS: Database server responded to ping (SELECT 1).
[CHECK 2/5] Verifying 7 portfolio schema tables...
  --> [OK] Table 'admin_users' exists.
  --> [OK] Table 'profile' exists.
  --> [OK] Table 'skills' exists.
  --> [OK] Table 'projects' exists.
  --> [OK] Table 'education' exists.
  --> [OK] Table 'contact_messages' exists.
  --> [OK] Table 'social_links' exists.
[CHECK 3/5] Validating Admin User Credentials...
  --> [OK] Found Admin User: 'admin' (admin@janarthanan.dev)
  --> [OK] Password hash check passed with default password.
[CHECK 4/5] Testing full CRUD pipeline...
  --> [CRUD: CREATE] Successfully inserted test record.
  --> [CRUD: READ] Successfully retrieved record (ID: 10).
  --> [CRUD: UPDATE] Successfully updated record proficiency.
  --> [CRUD: DELETE] Successfully deleted test record.
[CHECK 5/5] Checking data row counts...
  â€¢ Projects         : 3 active showcase items
  â€¢ Skills           : 9 technical proficiencies
  â€¢ Education        : 1 academic records
  â€¢ Inquiries        : 0 messages received
  â€¢ Social Links     : 4 social links
======================================================================
 ALL DIAGNOSTIC CHECKS PASSED SUCCESSFULLY (READY FOR PRODUCTION)
======================================================================
```

---

## ðŸ›¡ï¸ Default Admin Credentials

- **Username**: `admin`
- **Email**: `admin@janarthanan.dev`
- **Password**: `AdminPass@2026!`
- **Access Route**: `http://localhost:5000/admin/login`

*(You can modify these credentials securely anytime from the **Admin Account Settings** tab at `http://localhost:5000/admin/dashboard#settings`)*

---

## âš ï¸ Troubleshooting Common MySQL Errors

| Error | Root Cause | Solution |
| :--- | :--- | :--- |
| `OperationalError: (2003, "Can't connect to MySQL server on 'localhost'")` | MySQL service is not running | Start MySQL service via Windows Services (`services.msc`) or XAMPP Control Panel. |
| `OperationalError: (1045, "Access denied for user 'root'@'localhost'")` | Incorrect `DB_PASSWORD` in `.env` | Verify your MySQL password. If root has no password, set `DB_PASSWORD=` (blank). |
| `OperationalError: (1049, "Unknown database 'janarthanan_portfolio'")` | Database not created yet | Run `python init_db.py` (it attempts auto-creation) or execute `CREATE DATABASE janarthanan_portfolio;`. |
| `OperationalError: SSL connection error` | Cloud MySQL requires SSL | Ensure `ssl_mode=REQUIRED` is appended to `DATABASE_URL` or `DB_SSL=True`. |
