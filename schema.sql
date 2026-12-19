-- ==============================================================================
-- JANARTHANAN DEVELOPER PORTFOLIO - MYSQL DATABASE SCHEMA
-- Compatible with MySQL 5.7, 8.0, 8.4+ and MariaDB
-- Character set: utf8mb4 (Full Unicode & Emoji support)
-- ==============================================================================

CREATE DATABASE IF NOT EXISTS `portfolio_db`
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE `portfolio_db`;

-- 1. Table: admin_users
CREATE TABLE IF NOT EXISTS `admin_users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(80) NOT NULL UNIQUE,
    `email` VARCHAR(120) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `is_active` BOOLEAN DEFAULT TRUE,
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `last_login` DATETIME NULL,
    INDEX `idx_admin_username` (`username`),
    INDEX `idx_admin_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Table: profile
CREATE TABLE IF NOT EXISTS `profile` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `full_name` VARCHAR(100) NOT NULL DEFAULT 'RAJA JANARTHANAN A',
    `headline` VARCHAR(200) NOT NULL DEFAULT 'CSE Student | Aspiring Full Stack Developer',
    `bio` TEXT NOT NULL,
    `career_objective` TEXT NOT NULL,
    `strengths` TEXT NULL,
    `ai_ml_focus_title` VARCHAR(120) NOT NULL DEFAULT 'AI & ML Focus',
    `ai_ml_focus_description` VARCHAR(2000) NOT NULL DEFAULT 'Convolutional models, predictive analytics & Grad-CAM.',
    `backend_precision_title` VARCHAR(120) NOT NULL DEFAULT 'Backend Precision',
    `backend_precision_description` VARCHAR(2000) NOT NULL DEFAULT 'REST APIs, MySQL relational schemas, and SQLAlchemy ORM.',
    `college_name` VARCHAR(255) NULL DEFAULT 'Anna University Affiliated Engineering College',
    `degree_department` VARCHAR(255) NULL DEFAULT 'B.E. Computer Science and Engineering',
    `academic_year` VARCHAR(100) NULL DEFAULT '2022 - 2026',
    `cgpa` VARCHAR(50) NULL DEFAULT '8.5+',
    `certifications` TEXT NULL,
    `internship_details` TEXT NULL,
    `github_url` VARCHAR(255) NULL DEFAULT 'https://github.com/janarthanan',
    `linkedin_url` VARCHAR(255) NULL DEFAULT 'https://linkedin.com/in/janarthanan',
    `twitter_url` VARCHAR(255) NULL,
    `leetcode_url` VARCHAR(255) NULL,
    `email` VARCHAR(120) NOT NULL,
    `phone` VARCHAR(30) NULL,
    `location` VARCHAR(150) NULL DEFAULT 'India',
    `resume_url` VARCHAR(255) NULL,
    `profile_image` VARCHAR(255) NULL,
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Table: skills
CREATE TABLE IF NOT EXISTS `skills` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(80) NOT NULL UNIQUE,
    `category` VARCHAR(50) NOT NULL DEFAULT 'Backend',
    `proficiency` INT NOT NULL DEFAULT 80,
    `icon_class` VARCHAR(80) NULL,
    `display_order` INT DEFAULT 0,
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_skill_category` (`category`),
    INDEX `idx_skill_order` (`display_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Table: projects
CREATE TABLE IF NOT EXISTS `projects` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `title` VARCHAR(150) NOT NULL,
    `slug` VARCHAR(180) NOT NULL UNIQUE,
    `subtitle` VARCHAR(255) NULL,
    `description` TEXT NOT NULL,
    `detailed_content` TEXT NULL,
    `technologies` VARCHAR(255) NOT NULL,
    `image_url` VARCHAR(255) NULL,
    `github_url` VARCHAR(255) NULL,
    `live_demo_url` VARCHAR(255) NULL,
    `is_featured` BOOLEAN DEFAULT TRUE,
    `display_order` INT DEFAULT 0,
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_project_slug` (`slug`),
    INDEX `idx_project_featured` (`is_featured`),
    INDEX `idx_project_order` (`display_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Table: education
CREATE TABLE IF NOT EXISTS `education` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `degree` VARCHAR(120) NOT NULL,
    `institution` VARCHAR(180) NOT NULL,
    `field_of_study` VARCHAR(120) NULL DEFAULT 'Computer Science & Engineering',
    `grade_or_gpa` VARCHAR(50) NULL,
    `start_year` VARCHAR(10) NOT NULL,
    `end_year` VARCHAR(20) NOT NULL,
    `description` TEXT NULL,
    `display_order` INT DEFAULT 0,
    INDEX `idx_education_order` (`display_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Table: contact_messages
CREATE TABLE IF NOT EXISTS `contact_messages` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL,
    `email` VARCHAR(120) NOT NULL,
    `subject` VARCHAR(200) NOT NULL,
    `message` TEXT NOT NULL,
    `ip_address` VARCHAR(64) NULL,
    `is_read` BOOLEAN DEFAULT FALSE,
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_message_read` (`is_read`),
    INDEX `idx_message_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Table: social_links
CREATE TABLE IF NOT EXISTS `social_links` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `platform` VARCHAR(60) NOT NULL,
    `url` VARCHAR(255) NOT NULL,
    `icon_class` VARCHAR(60) NOT NULL,
    `display_order` INT DEFAULT 0,
    `is_active` BOOLEAN DEFAULT TRUE,
    INDEX `idx_social_active` (`is_active`),
    INDEX `idx_social_order` (`display_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
