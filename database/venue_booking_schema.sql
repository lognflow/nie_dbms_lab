CREATE DATABASE IF NOT EXISTS venue_booking_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE venue_booking_db;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS booking_slot_locks;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS venues;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS campuses;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE campuses (
  campus_id INT AUTO_INCREMENT PRIMARY KEY,
  campus_name VARCHAR(120) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE users (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(160) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  campus_id INT NULL,
  designation VARCHAR(120) NOT NULL,
  role ENUM('Admin', 'User') NOT NULL DEFAULT 'User',
  CONSTRAINT fk_users_campus
    FOREIGN KEY (campus_id) REFERENCES campuses(campus_id)
    ON UPDATE CASCADE
    ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE venues (
  venue_id INT AUTO_INCREMENT PRIMARY KEY,
  campus_id INT NOT NULL,
  venue_name VARCHAR(140) NOT NULL,
  building_name VARCHAR(140) NOT NULL,
  capacity INT NOT NULL,
  CONSTRAINT fk_venues_campus
    FOREIGN KEY (campus_id) REFERENCES campuses(campus_id)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  UNIQUE KEY uq_venue_per_building (campus_id, venue_name, building_name)
) ENGINE=InnoDB;

CREATE TABLE bookings (
  booking_id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  venue_id INT NOT NULL,
  event_name VARCHAR(160) NOT NULL,
  purpose TEXT NOT NULL,
  event_date DATE NOT NULL,
  start_time TIME NOT NULL,
  end_time TIME NOT NULL,
  status ENUM('Confirmed', 'Cancelled') NOT NULL DEFAULT 'Confirmed',
  cancel_reason TEXT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_bookings_user
    FOREIGN KEY (user_id) REFERENCES users(user_id)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT fk_bookings_venue
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
    ON UPDATE RESTRICT
    ON DELETE RESTRICT
) ENGINE=InnoDB;

INSERT INTO campuses (campus_name) VALUES
('Main Campus'),
('Engineering Campus'),
('City Campus');

INSERT INTO users (name, email, password_hash, campus_id, designation, role) VALUES
('Principal Admin', 'principal@gmail.com', '$2b$12$qXs8dxYlOMwjheHfr6/U/.0qvaYl6/Lv57ol12Rs4K1Biaycw5jLe', NULL, 'Principal', 'Admin'),
('CSE HOD', 'hod.cse@gmail.com', '$2b$12$qXs8dxYlOMwjheHfr6/U/.0qvaYl6/Lv57ol12Rs4K1Biaycw5jLe', 2, 'HOD-CSE', 'User'),
('Registrar Office', 'registrar@gmail.com', '$2b$12$qXs8dxYlOMwjheHfr6/U/.0qvaYl6/Lv57ol12Rs4K1Biaycw5jLe', 1, 'Registrar', 'User');

INSERT INTO venues (campus_id, venue_name, building_name, capacity) VALUES
(1, 'Main Auditorium', 'Administration Block', 600),
(1, 'Seminar Hall A', 'Academic Block', 120),
(2, 'CSE Conference Hall', 'Computer Science Block', 90),
(2, 'Innovation Lab', 'Research Block', 60),
(3, 'City Seminar Hall', 'Extension Center', 150);
