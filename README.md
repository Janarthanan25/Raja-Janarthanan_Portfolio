# Janarthanan — Professional Full Stack Developer Portfolio

A high-performance, dark-cinematic personal portfolio website engineered with **Python Flask**, **SQLAlchemy ORM**, **MySQL**, **GSAP**, **Three.js**, **AOS**, and **Bootstrap 5**.

Designed for **Janarthanan** (Computer Science & Engineering Student | Aspiring Full Stack Developer).

---

## 🌟 Architecture & Tech Stack

### Frontend
- **HTML5 & Modern CSS3**: Custom glassmorphism design system, neon glow accents, CSS grid/flexbox layouts.
- **JavaScript (ES6+)**: Interactive UI logic, async API fetching, dynamic form submissions.
- **GSAP (GreenSock)**: Hero entrance animations, timeline sequencing, mouse hover parallax.
- **AOS (Animate On Scroll)**: Smooth viewport-triggered reveals.
- **Three.js**: Interactive 3D particle constellation / neural network background canvas.
- **Lucide Icons**: Clean, modern SVG icon set.
- **Bootstrap 5 (Grid & Utility)**: Selective responsive grid without bloated default styles.

### Backend
- **Python 3.10+ & Flask**: Modular REST API and server-rendered view architecture.
- **Flask-SQLAlchemy**: Object-relational mapping (ORM) with clean data abstractions.
- **Flask-Migrate**: Alembic-powered database migrations.
- **Flask-WTF & Flask-Limiter**: CSRF protection, secure cookie handling, and IP rate limiting on public forms.
- **Werkzeug Security**: Cryptographically secure SHA-256 password hashing.

### Database
- **MySQL (Primary / Production)**: Hosted on Aiven / Railway / AWS / Local MySQL.
- **SQLite (Fallback / Local Dev)**: Automatic zero-config fallback for instant local testing.

---

## 📁 Project Directory Structure

```text
portfolio/
├── .vscode/
│   ├── launch.json              # 1-Click VS Code debugging profile
│   └── settings.json            # VS Code workspace settings & interpreter path
├── instance/                    # Local SQLite database & secrets storage
│   └── portfolio.db             # Local SQLite database (git-ignored)
├── migrations/                  # Alembic database migration scripts
├── static/
│   ├── css/
│   │   ├── style.css            # Dark cinematic theme, glowing effects, glassmorphism
│   │   └── admin.css            # Modern dark admin dashboard UI
│   ├── js/
│   │   ├── main.js              # Core interactivity & contact AJAX handler
│   │   ├── animations.js        # GSAP, Three.js & AOS initialization
│   │   └── admin.js             # Admin dashboard CRUD & analytics scripts
│   ├── images/                  # Profile & project showcase assets
│   └── uploads/                 # Dynamically uploaded images & resumes
├── templates/
│   ├── base.html                # Master layout template (meta, nav, footer, scripts)
│   ├── index.html               # Main portfolio landing page (all sections)
│   ├── about.html               # Deep-dive about section / bio
│   ├── projects.html            # Detailed project catalog
│   ├── contact.html             # Dedicated contact form page
│   ├── admin_login.html         # Secure admin login modal / page
│   └── admin_dashboard.html     # Real-time admin control panel
├── .env                         # Local environment variables (git-ignored)
├── .env.example                 # Environment variables blueprint
├── .gitignore                   # Comprehensive git exclusions
├── app.py                       # Application factory, routing, CLI commands
├── config.py                    # Multi-environment configuration manager
├── models.py                    # SQLAlchemy ORM models (7 schema tables)
├── requirements.txt             # Pinned production dependencies
└── README.md                    # Project documentation & execution guide
```

---

## 🚀 Getting Started (Phase 1 Setup)

### 1. Prerequisites
- **Python 3.10+**: Ensure Python is installed (`python --version` or `py --version`).
- **VS Code**: Recommended code editor.
- **MySQL Server** (Optional for local dev, SQLite is active by default).

### 2. Virtual Environment Setup

Open PowerShell or Command Prompt inside the project root:

```bash
# Create a virtual environment
python -m venv venv

# Activate virtual environment on Windows:
.\venv\Scripts\activate

# (On macOS / Linux):
# source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Environment Variables Configuration

Copy `.env.example` to `.env` (already done for you):
```bash
cp .env.example .env
```

Key environment options in `.env`:
- `USE_MYSQL=False` (default): Uses local SQLite database in `instance/portfolio.db` for instant setup.
- `USE_MYSQL=True`: Connects to your local or cloud MySQL database specified by `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`.

### 5. Initialize Database & Seed Default Data

```bash
flask init-db
```
This command automatically:
1. Creates all database tables (`admin_users`, `profile`, `skills`, `projects`, `education`, `contact_messages`, `social_links`).
2. Seeds Janarthanan's default bio, skills, education, and 3 flagship projects.
3. Creates the default admin account:
   - **Username**: `admin`
   - **Password**: `AdminPass@2026!`

### 6. Run Development Server

```bash
flask run --host=0.0.0.0 --port=5000 --debug
# or simply:
python app.py
```

Visit in your browser: `http://localhost:5000`

---

## 🛠️ VS Code 1-Click Debugging

1. Open this folder in VS Code (`code .`).
2. Press `F5` or go to **Run & Debug** and select **"Python: Flask (Janarthanan Portfolio)"**.
3. VS Code will automatically activate `.venv` and launch the debugging session.

---

## 🗺️ Project Development Roadmap

- [x] **Phase 1**: Folder structure and environment setup
- [x] **Phase 2**: Complete frontend design (HTML templates, CSS design system, typography, Lucide icons, Admin Account Settings)
- [x] **Phase 3**: Animations & responsive design (GSAP hero, Three.js 3D canvas, AOS scroll reveals, tilt cards, mobile drawer)
- [x] **Phase 4**: Flask backend & REST APIs expansion (Full CRUD for Projects, Skills, Education, Profile, Contact rate limiting)
- [x] **Phase 5**: MySQL database integration & migrations (Local/Cloud MySQL, SQLAlchemy ORM, Flask-Migrate, schema/seed scripts) *(Current Phase)*
- [ ] **Phase 6**: Admin dashboard & authentication (Session auth, CRUD UI for projects, skills, messages)
- [ ] **Phase 7**: End-to-end testing, security validation, and bug fixing
- [ ] **Phase 8**: Production deployment (GitHub & Render configuration)

For comprehensive API details, see [`API_DOCUMENTATION.md`](API_DOCUMENTATION.md).
For MySQL setup instructions, see [`MYSQL_SETUP_GUIDE.md`](MYSQL_SETUP_GUIDE.md).
