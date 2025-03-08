-- Employee Records MySQL Database Schema

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS employee_db;

-- Use the employee database
USE employee_db;

-- Create employees table
CREATE TABLE IF NOT EXISTS employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    department VARCHAR(50) NOT NULL,
    designation VARCHAR(50) NOT NULL,
    salary DECIMAL(10, 2) NOT NULL,
    date_of_joining DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Add indexes for frequently queried columns
    INDEX idx_department (department),
    INDEX idx_designation (designation),
    INDEX idx_date_of_joining (date_of_joining)
);

-- Create users and permissions (update with secure passwords in production)
CREATE USER IF NOT EXISTS 'employee_app'@'localhost' IDENTIFIED BY 'secure_password';
GRANT SELECT, INSERT, UPDATE ON employee_db.* TO 'employee_app'@'localhost';
FLUSH PRIVILEGES;
