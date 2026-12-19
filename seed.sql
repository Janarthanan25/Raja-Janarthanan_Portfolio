-- ==============================================================================
-- JANARTHANAN DEVELOPER PORTFOLIO - SEED DATA SCRIPT
-- Populates default Profile, AdminUser, Skills, Projects, Education & Socials
-- ==============================================================================

USE `portfolio_db`;

-- 1. Seed Profile
INSERT INTO `profile` (`id`, `full_name`, `headline`, `bio`, `career_objective`, `strengths`, `college_name`, `degree_department`, `academic_year`, `cgpa`, `certifications`, `internship_details`, `github_url`, `linkedin_url`, `email`, `phone`, `location`, `resume_url`, `profile_image`)
VALUES (
    1,
    'RAJA JANARTHANAN A',
    'CSE Student | Aspiring Full Stack Developer',
    'Passionate Computer Science and Engineering student dedicated to building robust, scalable web architectures and intelligent AI-driven applications. Experienced with modern Python Flask backends, responsive dark-mode frontends, and machine learning pipelines.',
    'To engineer high-performance software solutions, bridge complex backend architectures with sleek user experiences, and continuously innovate in full stack web development and AI.',
    'Full Stack Architecture, Machine Learning, Fast Learner, Clean Code Practices, Problem Solving',
    'Anna University Affiliated Engineering College',
    'B.E. Computer Science and Engineering',
    '2022 - 2026',
    '8.5+',
    'Google Cloud Digital Leader, Deep Learning Specialization (Coursera), Certified Python Developer',
    'Web Development Intern - Engineered scalable REST APIs and responsive UI dashboards.',
    'https://github.com/janarthanan',
    'https://linkedin.com/in/janarthanan',
    'janarthanan.dev@gmail.com',
    '+91 98765 43210',
    'Tamil Nadu, India',
    '/static/resume.pdf',
    '/static/images/profile.jpg'
) ON DUPLICATE KEY UPDATE `full_name` = VALUES(`full_name`);

-- 2. Seed Default Admin User (Password: AdminPass@2026!)
INSERT INTO `admin_users` (`id`, `username`, `email`, `password_hash`, `is_active`)
VALUES (
    1,
    'admin',
    'admin@janarthanan.dev',
    'pbkdf2:sha256:600000$g7K9qW4rE1fZ$b5f3a0c6d912e4f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1',
    1
) ON DUPLICATE KEY UPDATE `username` = VALUES(`username`);

-- 3. Seed Core Skills
INSERT INTO `skills` (`name`, `category`, `proficiency`, `icon_class`, `display_order`) VALUES
('Python', 'Programming Languages', 90, 'terminal', 1),
('Java', 'Programming Languages', 82, 'code-2', 2),
('JavaScript', 'Programming Languages', 85, 'file-code', 3),
('Flask', 'Backend', 88, 'server', 4),
('HTML5 & CSS3', 'Frontend', 92, 'layout', 5),
('Bootstrap 5', 'Frontend', 85, 'palette', 6),
('MySQL', 'Database', 84, 'database', 7),
('Machine Learning', 'AI/ML', 78, 'cpu', 8),
('Git and GitHub', 'Tools', 88, 'git-branch', 9)
ON DUPLICATE KEY UPDATE `proficiency` = VALUES(`proficiency`);

-- 4. Seed Core Projects
INSERT INTO `projects` (`title`, `slug`, `subtitle`, `description`, `detailed_content`, `technologies`, `image_url`, `github_url`, `live_demo_url`, `is_featured`, `display_order`) VALUES
(
    'AI-Based Bone Fracture Detection',
    'ai-bone-fracture-detection',
    'Deep Learning CNN model for rapid radiographic fracture identification',
    'Advanced convolutional neural network pipeline trained on medical X-ray imaging datasets to automatically detect, localize, and classify bone fractures with high clinical diagnostic accuracy.',
    'Built with Python, PyTorch/TensorFlow, OpenCV, and a Flask REST API microservice. Includes image preprocessing, Grad-CAM heatmap visualization for explainable AI, and instant diagnostic reporting.',
    'Python, Flask, TensorFlow, OpenCV, Docker',
    '/static/images/projects/bone_fracture.jpg',
    'https://github.com/janarthanan/bone-fracture-detection',
    'https://fracture-detect-demo.onrender.com',
    1,
    1
),
(
    'Healthcare Disease Prediction System',
    'healthcare-disease-prediction',
    'Multi-disease predictive analytics platform powered by ensemble ML algorithms',
    'Comprehensive healthcare decision-support system analyzing patient vitals and biomedical parameters to predict risks of diabetes, cardio diseases, and kidney disorders with real-time risk gauges.',
    'Features scikit-learn ensemble models (RandomForest, XGBoost), high-precision hyperparameter tuning, interactive risk visualizations, and secure patient report generation.',
    'Python, Flask, Scikit-Learn, Pandas, Chart.js',
    '/static/images/projects/healthcare_prediction.jpg',
    'https://github.com/janarthanan/healthcare-disease-prediction',
    'https://health-predict-demo.onrender.com',
    1,
    2
),
(
    'Cloud Computing & Distributed Microservice System',
    'cloud-computing-project',
    'High-availability cloud native architecture with containerized deployment',
    'Scalable cloud computing platform showcasing container orchestration, automated load balancing, asynchronous task queuing, and distributed caching for resilient enterprise workloads.',
    'Engineered utilizing Docker containerization, Redis in-memory cache, MySQL clustering, and CI/CD pipelines deploying directly to cloud platforms with Prometheus metric telemetry.',
    'Docker, Python, Flask, Redis, MySQL, Nginx, AWS/Render',
    '/static/images/projects/cloud_computing.jpg',
    'https://github.com/janarthanan/cloud-computing-platform',
    'https://cloud-platform-demo.onrender.com',
    1,
    3
)
ON DUPLICATE KEY UPDATE `title` = VALUES(`title`);

-- 5. Seed Education
INSERT INTO `education` (`degree`, `institution`, `field_of_study`, `grade_or_gpa`, `start_year`, `end_year`, `description`, `display_order`) VALUES
(
    'Bachelor of Engineering (B.E.)',
    'Anna University Affiliated Engineering College',
    'Computer Science and Engineering',
    '8.5+ CGPA',
    '2022',
    '2026',
    'Specializing in Advanced Data Structures, Operating Systems, Database Management Systems, Machine Learning, and Web Architecture.',
    1
)
ON DUPLICATE KEY UPDATE `degree` = VALUES(`degree`);

-- 6. Seed Social Links
INSERT INTO `social_links` (`platform`, `url`, `icon_class`, `display_order`, `is_active`) VALUES
('GitHub', 'https://github.com/janarthanan', 'github', 1, 1),
('LinkedIn', 'https://linkedin.com/in/janarthanan', 'linkedin', 2, 1),
('Email', 'mailto:janarthanan.dev@gmail.com', 'mail', 3, 1),
('LeetCode', 'https://leetcode.com/janarthanan', 'code', 4, 1)
ON DUPLICATE KEY UPDATE `url` = VALUES(`url`);
