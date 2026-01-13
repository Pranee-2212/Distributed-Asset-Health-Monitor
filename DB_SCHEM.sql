-- ======================================================
-- DATABASE FOR SERVICE A: MONITOR SERVICE
-- ======================================================
CREATE DATABASE IF NOT EXISTS monitor_db;
USE monitor_db;

CREATE TABLE assets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    url VARCHAR(255) NOT NULL,
    check_interval INT DEFAULT 60, -- Frequency of pings in seconds
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ======================================================
-- DATABASE FOR SERVICE B: LOGGING/HISTORY SERVICE
-- ======================================================
CREATE DATABASE IF NOT EXISTS history_db;
USE history_db;

CREATE TABLE health_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    asset_id INT NOT NULL,           -- Logical link to monitor_db.assets.id
    status_code INT,                -- e.g., 200, 404, 500
    latency_ms INT,                 -- Response time in milliseconds
    checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);