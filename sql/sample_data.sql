USE mini_cloud_storage;

-- Roles
INSERT INTO roles (role_id, role_name) VALUES
    (1, 'admin'),
    (2, 'user')
ON DUPLICATE KEY UPDATE role_name = VALUES(role_name);

-- Sample admin user.
-- Password below is a placeholder hash — DO NOT use it as-is.
-- Create the real admin through the app, or generate a hash with:
--   python -c "from werkzeug.security import generate_password_hash as g; print(g('YourPassword123'))"
INSERT INTO users (full_name, username, email, password_hash, role_id)
VALUES ('System Admin', 'admin', 'admin@example.com',
        'REPLACE_WITH_GENERATED_HASH', 1);

-- Sample regular user (same note about the password hash applies)
INSERT INTO users (full_name, username, email, password_hash, role_id)
VALUES ('Test User', 'testuser', 'testuser@example.com',
        'REPLACE_WITH_GENERATED_HASH', 2);

-- A couple of sample file records (assumes user_id 2 = testuser)
INSERT INTO files (user_id, original_filename, stored_filename, file_type, file_size)
VALUES
    (2, 'resume.pdf',      '2_a1b2c3_resume.pdf',      'pdf', 245678),
    (2, 'vacation.jpg',    '2_d4e5f6_vacation.jpg',    'jpg', 3456789);
