-- MySQL 8.0 Schema for Calls Dashboard (Step 1)
-- Mirrors Django models in calls/models.py

CREATE DATABASE IF NOT EXISTS calls_dashboard
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE calls_dashboard;

CREATE TABLE IF NOT EXISTS districts (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  code VARCHAR(16) NOT NULL UNIQUE,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS calls (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  external_call_id VARCHAR(64) NOT NULL UNIQUE,
  district_id BIGINT NOT NULL,
  call_time DATETIME(6) NOT NULL,
  issue_type VARCHAR(80) NOT NULL,
  wait_time_seconds INT UNSIGNED NOT NULL,
  duration_seconds INT UNSIGNED NOT NULL,
  status VARCHAR(20) NOT NULL,
  resolved TINYINT(1) NOT NULL DEFAULT 0,
  is_simulated TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  CONSTRAINT fk_calls_district FOREIGN KEY (district_id)
    REFERENCES districts (id) ON DELETE RESTRICT,
  CONSTRAINT chk_calls_status CHECK (status IN ('answered', 'abandoned')),
  CONSTRAINT chk_calls_wait_nonneg CHECK (wait_time_seconds >= 0),
  CONSTRAINT chk_calls_duration_nonneg CHECK (duration_seconds >= 0),
  CONSTRAINT chk_calls_abandoned_zero_dur_unresolved CHECK (
    status = 'answered' OR (duration_seconds = 0 AND resolved = 0)
  ),
  INDEX idx_calls_district_time (district_id, call_time),
  INDEX idx_calls_time_status (call_time, status),
  INDEX idx_calls_issue_type (issue_type)
) ENGINE=InnoDB;
