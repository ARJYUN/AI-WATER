-- AquaCore Database Schema
CREATE DATABASE IF NOT EXISTS aquacore CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE aquacore;

-- 1. Role (lookup table)
CREATE TABLE IF NOT EXISTS Role (
  role_id   INT PRIMARY KEY AUTO_INCREMENT,
  role_name VARCHAR(50) UNIQUE NOT NULL
);

-- 2. User
CREATE TABLE IF NOT EXISTS User (
  user_id       INT PRIMARY KEY AUTO_INCREMENT,
  name          VARCHAR(100)  NOT NULL,
  email         VARCHAR(150)  UNIQUE NOT NULL,
  password_hash VARCHAR(255)  NOT NULL,
  role_id       INT,
  FOREIGN KEY (role_id) REFERENCES Role(role_id)
);

-- 3. DataCenter (core entity)
CREATE TABLE IF NOT EXISTS DataCenter (
  data_center_id INT PRIMARY KEY AUTO_INCREMENT,
  name           VARCHAR(100) NOT NULL,
  location       VARCHAR(150) NOT NULL
);

-- 4. AI_Workload
CREATE TABLE IF NOT EXISTS AI_Workload (
  workload_id    INT PRIMARY KEY AUTO_INCREMENT,
  name           VARCHAR(100) NOT NULL,
  type           VARCHAR(50)  NOT NULL,
  data_center_id INT,
  FOREIGN KEY (data_center_id) REFERENCES DataCenter(data_center_id) ON DELETE SET NULL
);

-- 5. Water_Consumption
CREATE TABLE IF NOT EXISTS Water_Consumption (
  water_id          INT PRIMARY KEY AUTO_INCREMENT,
  water_used_liters DECIMAL(10,2) NOT NULL,
  date              DATE NOT NULL,
  data_center_id    INT,
  workload_id       INT,
  FOREIGN KEY (data_center_id) REFERENCES DataCenter(data_center_id) ON DELETE CASCADE,
  FOREIGN KEY (workload_id)    REFERENCES AI_Workload(workload_id)   ON DELETE SET NULL
);

-- 6. Cooling_System (1:1 with DataCenter)
CREATE TABLE IF NOT EXISTS Cooling_System (
  cooling_id     INT PRIMARY KEY AUTO_INCREMENT,
  type           VARCHAR(100)   NOT NULL,
  efficiency     DECIMAL(5,2)   NOT NULL,
  data_center_id INT UNIQUE,
  FOREIGN KEY (data_center_id) REFERENCES DataCenter(data_center_id) ON DELETE CASCADE
);

-- 7. Monitoring (many-to-many bridge: User <-> DataCenter)
CREATE TABLE IF NOT EXISTS Monitoring (
  user_id        INT NOT NULL,
  data_center_id INT NOT NULL,
  PRIMARY KEY (user_id, data_center_id),
  FOREIGN KEY (user_id)        REFERENCES User(user_id)              ON DELETE CASCADE,
  FOREIGN KEY (data_center_id) REFERENCES DataCenter(data_center_id) ON DELETE CASCADE
);

-- 8. Optimization_Log (audit trail)
CREATE TABLE IF NOT EXISTS Optimization_Log (
  log_id         INT PRIMARY KEY AUTO_INCREMENT,
  data_center_id INT,
  timestamp      DATETIME DEFAULT CURRENT_TIMESTAMP,
  note           TEXT,
  FOREIGN KEY (data_center_id) REFERENCES DataCenter(data_center_id) ON DELETE SET NULL
);
