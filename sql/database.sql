-- ============================================================
-- Mini Cloud Storage Application - Database Schema
-- ============================================================
-- Safe to re-run: this drops any existing copy of the database
-- first, so partial/failed runs never leave you with duplicate
-- index or "table already exists" errors.

DROP DATABASE IF EXISTS mini_cloud_storage;

CREATE DATABASE IF NOT EXISTS mini_cloud_storage
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE mini_cloud_storage;

-- ------------------------------------------------------------
-- Table: roles
-- Stores the two roles used by the app (admin / user)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS roles (
    role_id     INT AUTO_INCREMENT PRIMARY KEY,
    role_name   VARCHAR(50) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table: users
-- role_id -> roles.role_id  (1 = admin, 2 = user)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    user_id         INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(100) NOT NULL,
    username        VARCHAR(50)  NOT NULL UNIQUE,
    email           VARCHAR(100) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role_id         INT NOT NULL DEFAULT 2,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_users_role
        FOREIGN KEY (role_id) REFERENCES roles(role_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table: files
-- user_id -> users.user_id  (owner of the file)
-- Deleting a user cascades and removes their file records too.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS files (
    file_id             INT AUTO_INCREMENT PRIMARY KEY,
    user_id             INT NOT NULL,
    original_filename   VARCHAR(255) NOT NULL,
    stored_filename      VARCHAR(255) NOT NULL UNIQUE,
    file_type           VARCHAR(20)  NOT NULL,
    file_size           BIGINT NOT NULL,
    upload_date         TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_files_user
        FOREIGN KEY (user_id) REFERENCES users(user_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE INDEX idx_files_user ON files(user_id);
CREATE INDEX idx_files_type ON files(file_type);
CREATE INDEX idx_users_role ON users(role_id);

-- ============================================================
-- ER Diagram (explanation)
-- ============================================================
-- roles (1) ────────< (many) users
--     roles.role_id  <-- users.role_id
--     One role (admin/user) can be assigned to many users.
--
-- users (1) ────────< (many) files
--     users.user_id  <-- files.user_id
--     One user can own many files. If the user is deleted,
--     ON DELETE CASCADE removes their file records automatically.
--
-- roles is a small lookup table rather than an ENUM column so
-- new roles could be added later (e.g. "moderator") without an
-- ALTER TABLE on users.
-- ============================================================
