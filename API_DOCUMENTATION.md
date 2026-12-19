# Janarthanan Portfolio — REST API Documentation

Base URL: `http://localhost:5000/api` (Local) or `https://<your-render-app>.onrender.com/api` (Production)

All API responses follow standard JSON envelopes with explicit HTTP status codes:
- **Success (`2xx`)**: `{"status": "success", "message": "...", "data": ...}`
- **Client Error (`4xx`)**: `{"status": "error", "error": "...", "message": "..."}`
- **Server Error (`5xx`)**: `{"status": "error", "error": "Internal Server Error", "message": "..."}`

---

## 1. Authentication & Session Management

### `POST /api/auth/login`
Authenticates the admin user and initializes a secure session.

- **Request Body (JSON):**
  ```json
  {
    "username": "admin",
    "password": "AdminPass@2026!"
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "status": "success",
    "message": "Welcome back, admin! Authenticated successfully.",
    "data": {
      "id": 1,
      "username": "admin",
      "email": "admin@janarthanan.dev",
      "last_login": "2026-10-31T12:00:00Z"
    }
  }
  ```
- **Error (401 Unauthorized):**
  ```json
  {
    "status": "error",
    "error": "Unauthorized",
    "message": "Invalid credentials provided."
  }
  ```

---

### `POST /api/auth/logout`
Terminates the current admin session.

- **Response (200 OK):**
  ```json
  {
    "status": "success",
    "message": "Admin session terminated successfully."
  }
  ```

---

### `GET /api/auth/me`
Retrieves current admin identity if session is active.

- **Response (200 OK):**
  ```json
  {
    "status": "success",
    "data": {
      "id": 1,
      "username": "admin",
      "email": "admin@janarthanan.dev",
      "is_active": true
    }
  }
  ```
- **Error (401 Unauthorized):** No active session.

---

## 2. Public Contact Inquiries

### `POST /api/contact`
Submits a contact inquiry from the portfolio form. Includes input validation and rate limiting.

- **Rate Limit:** 5 requests per 10 minutes per IP address.
- **Request Body (JSON):**
  ```json
  {
    "name": "Alex Mercer",
    "email": "alex.mercer@company.com",
    "subject": "Full Stack Developer Opportunity",
    "message": "Hello Janarthanan, I reviewed your bone fracture detection project and would like to discuss an engineering role."
  }
  ```
- **Validation Rules:**
  - `name`: 2 to 100 characters.
  - `email`: Valid RFC format, max 120 characters.
  - `subject`: 2 to 200 characters.
  - `message`: 5 to 4000 characters.
- **Response (201 Created):**
  ```json
  {
    "status": "success",
    "message": "Thank you! Your message has been sent successfully. Janarthanan will reply shortly.",
    "data": {
      "id": 12,
      "name": "Alex Mercer",
      "subject": "Full Stack Developer Opportunity",
      "created_at": "2026-10-31 12:15:00"
    }
  }
  ```
- **Error (429 Too Many Requests):** If rate limit is exceeded.

---

## 3. Projects Showcase API

### `GET /api/projects`
Retrieves all portfolio projects.

- **Query Parameters:**
  - `category` *(optional)*: Filter by string match (e.g. `?category=ai` or `?category=cloud`).
  - `featured` *(optional)*: Filter featured only (`?featured=true`).
- **Response (200 OK):**
  ```json
  {
    "status": "success",
    "count": 3,
    "data": [
      {
        "id": 1,
        "title": "AI-Based Bone Fracture Detection",
        "slug": "ai-bone-fracture-detection",
        "subtitle": "Deep Learning CNN model for radiographic fracture identification",
        "description": "Advanced CNN pipeline trained on medical X-ray radiographs...",
        "technologies": ["Python", "Flask", "TensorFlow", "OpenCV", "Docker"],
        "image_url": "/static/images/projects/bone_fracture.jpg",
        "github_url": "https://github.com/janarthanan/bone-fracture-detection",
        "live_demo_url": "https://fracture-detect-demo.onrender.com",
        "is_featured": true,
        "display_order": 1
      }
    ]
  }
  ```

---

### `GET /api/projects/<int:project_id>` or `GET /api/projects/slug/<slug>`
Retrieves single project details.

---

### `POST /api/projects` *(Admin Only)*
Creates a new project.

- **Request Body (JSON):**
  ```json
  {
    "title": "Distributed Caching Engine",
    "subtitle": "High-throughput Redis key-value cluster",
    "description": "Resilient cache implementation handling 10k+ ops/sec.",
    "technologies": ["Python", "Redis", "Docker"],
    "github_url": "https://github.com/janarthanan/caching-engine",
    "live_demo_url": "https://cache-demo.onrender.com",
    "is_featured": true,
    "display_order": 4
  }
  ```
- **Response (201 Created)**

---

### `PUT /api/projects/<int:project_id>` *(Admin Only)*
Updates existing project parameters.

- **Response (200 OK)**

---

### `DELETE /api/projects/<int:project_id>` *(Admin Only)*
Deletes a project.

- **Response (200 OK):** `{"status": "success", "message": "Project '...' deleted successfully."}`

---

## 4. Skills Management API

### `GET /api/skills`
Retrieves technical skills grouped by order and categories.

- **Query Parameters:** `?category=Backend`
- **Response (200 OK):**
  ```json
  {
    "status": "success",
    "count": 9,
    "categories": ["AI/ML", "Backend", "Database", "Frontend", "Programming Languages", "Tools"],
    "data": [
      {
        "id": 1,
        "name": "Python",
        "category": "Programming Languages",
        "proficiency": 90,
        "icon_class": "terminal",
        "display_order": 1
      }
    ]
  }
  ```

---

### `POST /api/skills` *(Admin Only)*
Adds a technical skill.

- **Request Body (JSON):**
  ```json
  {
    "name": "Docker",
    "category": "Tools",
    "proficiency": 80,
    "icon_class": "container",
    "display_order": 10
  }
  ```
- **Response (201 Created)**

---

### `PUT /api/skills/<int:skill_id>` *(Admin Only)*
Updates a skill.

---

### `DELETE /api/skills/<int:skill_id>` *(Admin Only)*
Deletes a skill.

---

## 5. Profile API

### `GET /api/profile`
Retrieves Janarthanan's public biographical and career data.

- **Response (200 OK)**

---

### `PUT /api/profile` *(Admin Only)*
Updates profile fields.

- **Request Body (JSON):**
  ```json
  {
    "headline": "Full Stack Engineer & AI Specialist",
    "bio": "Updated biography details..."
  }
  ```
- **Response (200 OK)**

---

## 6. Education API

### `GET /api/education`
Retrieves academic history timeline.

- **Response (200 OK)**

---

### `POST /api/education` *(Admin Only)*
Adds an academic degree or milestone.

- **Request Body (JSON):**
  ```json
  {
    "degree": "B.E. Computer Science and Engineering",
    "institution": "Anna University Affiliated College",
    "grade_or_gpa": "8.5+ CGPA",
    "start_year": "2022",
    "end_year": "2026",
    "description": "Core specializations in Data Structures, OS, and Machine Learning."
  }
  ```
- **Response (201 Created)**

---

### `PUT /api/education/<int:edu_id>` *(Admin Only)*
Updates education record.

---

### `DELETE /api/education/<int:edu_id>` *(Admin Only)*
Deletes education record.

---

## 7. Contact Messages API *(Admin Only)*

### `GET /api/messages`
Retrieves submitted inquiries. Supports `?unread_only=true`.

---

### `POST /api/messages/<int:message_id>/read`
Marks message as read.

---

### `DELETE /api/messages/<int:message_id>`
Deletes a message.
