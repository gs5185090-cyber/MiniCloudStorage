USE mini_cloud_storage;

DELIMITER //

-- Total storage used (in bytes) by a single user
DROP PROCEDURE IF EXISTS sp_user_storage_used //
CREATE PROCEDURE sp_user_storage_used(IN p_user_id INT)
BEGIN
    SELECT COALESCE(SUM(file_size), 0) AS storage_used,
           COUNT(*)                    AS total_files
    FROM files
    WHERE user_id = p_user_id;
END //

-- Platform-wide totals for the admin dashboard
DROP PROCEDURE IF EXISTS sp_admin_overview //
CREATE PROCEDURE sp_admin_overview()
BEGIN
    SELECT
        (SELECT COUNT(*) FROM users)                AS total_users,
        (SELECT COUNT(*) FROM files)                AS total_files,
        (SELECT COALESCE(SUM(file_size), 0) FROM files) AS total_storage_used;
END //

-- Delete a user and their files in one call (files cascade automatically,
-- this procedure just makes the intent explicit and transactional)
DROP PROCEDURE IF EXISTS sp_delete_user_cascade //
CREATE PROCEDURE sp_delete_user_cascade(IN p_user_id INT)
BEGIN
    START TRANSACTION;
        DELETE FROM files WHERE user_id = p_user_id;
        DELETE FROM users WHERE user_id = p_user_id;
    COMMIT;
END //

DELIMITER ;
