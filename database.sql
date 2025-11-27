-- Create Database
CREATE DATABASE IF NOT EXISTS disaster_management_system;
USE disaster_management_system;

-- Users Table (for all user types)
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    user_type ENUM('admin', 'donor', 'volunteer', 'rescue_team') NOT NULL,
    full_name VARCHAR(150),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Disasters Table
CREATE TABLE disasters (
    disaster_id INT PRIMARY KEY AUTO_INCREMENT,
    disaster_name VARCHAR(200) NOT NULL,
    disaster_type ENUM('Earthquake', 'Flood', 'Cyclone', 'Fire', 'Landslide', 'Other') NOT NULL,
    location VARCHAR(300) NOT NULL,
    severity ENUM('Low', 'Medium', 'High', 'Critical') NOT NULL,
    date_occurred DATE NOT NULL,
    description TEXT,
    status ENUM('Active', 'Under Control', 'Resolved') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Victims Table
CREATE TABLE victims (
    victim_id INT PRIMARY KEY AUTO_INCREMENT,
    disaster_id INT,
    name VARCHAR(150) NOT NULL,
    age INT,
    gender ENUM('Male', 'Female', 'Other'),
    contact VARCHAR(15),
    address TEXT,
    injury_status ENUM('Minor', 'Moderate', 'Severe', 'Critical', 'None'),
    medical_needs TEXT,
    status ENUM('Rescued', 'Missing', 'Deceased', 'Safe') DEFAULT 'Missing',
    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (disaster_id) REFERENCES disasters(disaster_id) ON DELETE CASCADE
);

-- Resources Table
CREATE TABLE resources (
    resource_id INT PRIMARY KEY AUTO_INCREMENT,
    resource_name VARCHAR(150) NOT NULL,
    resource_type ENUM('Food', 'Water', 'Medicine', 'Clothing', 'Shelter', 'Equipment', 'Other') NOT NULL,
    quantity INT NOT NULL,
    unit VARCHAR(50),
    location VARCHAR(300),
    status ENUM('Available', 'In Transit', 'Distributed', 'Exhausted') DEFAULT 'Available',
    added_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (added_by) REFERENCES users(user_id) ON DELETE SET NULL
);

-- Donations Table
CREATE TABLE donations (
    donation_id INT PRIMARY KEY AUTO_INCREMENT,
    donor_id INT,
    disaster_id INT,
    donation_type ENUM('Money', 'Food', 'Clothes', 'Medicine', 'Equipment', 'Other') NOT NULL,
    amount DECIMAL(10, 2),
    description TEXT,
    donation_date DATE DEFAULT (CURRENT_DATE),
    status ENUM('Pending', 'Received', 'Utilized') DEFAULT 'Pending',
    FOREIGN KEY (donor_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (disaster_id) REFERENCES disasters(disaster_id) ON DELETE CASCADE
);

-- Volunteers Table
CREATE TABLE volunteers (
    volunteer_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE,
    skills TEXT,
    availability ENUM('Available', 'Busy', 'Unavailable') DEFAULT 'Available',
    assigned_disaster INT,
    tasks_completed INT DEFAULT 0,
    rating DECIMAL(3, 2) DEFAULT 0.00,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_disaster) REFERENCES disasters(disaster_id) ON DELETE SET NULL
);

-- Rescue Teams Table
CREATE TABLE rescue_teams (
    team_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE,
    team_name VARCHAR(150) NOT NULL,
    specialization VARCHAR(200),
    assigned_disaster INT,
    members_count INT DEFAULT 1,
    equipment TEXT,
    status ENUM('Active', 'On Mission', 'Standby') DEFAULT 'Standby',
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_disaster) REFERENCES disasters(disaster_id) ON DELETE SET NULL
);

-- Insert Default Admin User (password: admin123)
INSERT INTO users (username, password, email, user_type, full_name) 
VALUES ('admin', 'admin123', 'admin@disaster.com', 'admin', 'System Administrator');

-- Sample Data for Testing
INSERT INTO disasters (disaster_name, disaster_type, location, severity, date_occurred, description, status) VALUES
('Kerala Floods 2024', 'Flood', 'Kerala, India', 'Critical', '2024-08-15', 'Severe flooding in multiple districts', 'Active'),
('Delhi Earthquake', 'Earthquake', 'Delhi NCR, India', 'High', '2024-09-10', '6.5 magnitude earthquake', 'Under Control');

INSERT INTO resources (resource_name, resource_type, quantity, unit, location, status, added_by) VALUES
('Rice Bags', 'Food', 500, 'Bags', 'Central Warehouse Delhi', 'Available', 1),
('Water Bottles', 'Water', 1000, 'Bottles', 'Relief Camp Kerala', 'Available', 1),
('First Aid Kits', 'Medicine', 200, 'Kits', 'Medical Center Mumbai', 'Available', 1);


-- Insert test volunteer users
INSERT INTO users (username, password, email, phone, user_type, full_name, address) VALUES
('volunteer1', 'pass123', 'john@volunteer.com', '9876543210', 'volunteer', 'John Doe', 'Delhi, India'),
('volunteer2', 'pass123', 'jane@volunteer.com', '9876543211', 'volunteer', 'Jane Smith', 'Mumbai, India');

-- Get the user_ids and insert into volunteers table
INSERT INTO volunteers (user_id, skills, availability) VALUES
((SELECT user_id FROM users WHERE username='volunteer1'), 'First Aid, Medical Support', 'Available'),
((SELECT user_id FROM users WHERE username='volunteer2'), 'Food Distribution, Rescue Operations', 'Available');

-- Add username and password columns to victims table
ALTER TABLE victims 
ADD COLUMN username VARCHAR(100) UNIQUE AFTER victim_id,
ADD COLUMN password VARCHAR(255) AFTER username;

-- Update existing victims to have login credentials (optional - for testing)
UPDATE victims 
SET username = CONCAT('victim', victim_id),
    password = 'victim123'
WHERE username IS NULL;

USE disaster_management_system;

ALTER TABLE victims
  ADD COLUMN username VARCHAR(100) UNIQUE AFTER victim_id,
  ADD COLUMN password VARCHAR(255) AFTER username,
  ADD COLUMN email VARCHAR(100) NULL AFTER password,
  ADD COLUMN photo_path VARCHAR(255) NULL AFTER address;

ALTER TABLE disasters
  ADD COLUMN lat DECIMAL(9,6) NULL,
  ADD COLUMN lng DECIMAL(9,6) NULL;
