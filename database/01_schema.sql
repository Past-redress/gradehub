-- GradeHub 大学成绩管理系统 - 数据库结构
-- 适用于 MySQL 8.x（Docker 初始化使用），同时兼容 H2 的 MySQL 模式以便本地开发自检
-- 使用前请先创建数据库：CREATE DATABASE gradehub CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE TABLE sys_user (
    id BIGINT NOT NULL AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL,
    password_hash VARCHAR(100) NOT NULL,
    real_name VARCHAR(50) NOT NULL,
    role VARCHAR(20) NOT NULL,
    enabled TINYINT(1) NOT NULL DEFAULT 1,
    email VARCHAR(100),
    phone VARCHAR(30),
    last_login_at DATETIME,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_sys_user PRIMARY KEY (id),
    CONSTRAINT uk_user_username UNIQUE (username)
);

CREATE TABLE auth_token (
    id BIGINT NOT NULL AUTO_INCREMENT,
    token_hash CHAR(64) NOT NULL,
    user_id BIGINT NOT NULL,
    expires_at DATETIME NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_auth_token PRIMARY KEY (id),
    CONSTRAINT uk_auth_token_hash UNIQUE (token_hash),
    CONSTRAINT fk_auth_token_user FOREIGN KEY (user_id) REFERENCES sys_user (id)
);

CREATE INDEX idx_auth_token_user ON auth_token (user_id);
CREATE INDEX idx_auth_token_expires ON auth_token (expires_at);

CREATE TABLE major (
    id BIGINT NOT NULL AUTO_INCREMENT,
    code VARCHAR(20) NOT NULL,
    name VARCHAR(80) NOT NULL,
    college VARCHAR(100) NOT NULL,
    degree VARCHAR(30) NOT NULL,
    duration INT NOT NULL,
    description VARCHAR(500),
    CONSTRAINT pk_major PRIMARY KEY (id),
    CONSTRAINT uk_major_code UNIQUE (code),
    CONSTRAINT uk_major_name UNIQUE (name)
);

CREATE TABLE teacher (
    id BIGINT NOT NULL AUTO_INCREMENT,
    user_id BIGINT NOT NULL,
    teacher_no VARCHAR(30) NOT NULL,
    gender VARCHAR(10) NOT NULL,
    title VARCHAR(30) NOT NULL,
    major_id BIGINT NOT NULL,
    phone VARCHAR(30),
    email VARCHAR(100),
    hire_date DATE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_teacher PRIMARY KEY (id),
    CONSTRAINT uk_teacher_no UNIQUE (teacher_no),
    CONSTRAINT uk_teacher_user UNIQUE (user_id),
    CONSTRAINT fk_teacher_user FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_teacher_major FOREIGN KEY (major_id) REFERENCES major (id)
);

CREATE TABLE class_group (
    id BIGINT NOT NULL AUTO_INCREMENT,
    code VARCHAR(30) NOT NULL,
    name VARCHAR(80) NOT NULL,
    major_id BIGINT NOT NULL,
    grade_year INT NOT NULL,
    advisor_id BIGINT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_class_group PRIMARY KEY (id),
    CONSTRAINT uk_class_code UNIQUE (code),
    CONSTRAINT fk_class_major FOREIGN KEY (major_id) REFERENCES major (id),
    CONSTRAINT fk_class_advisor FOREIGN KEY (advisor_id) REFERENCES teacher (id)
);

CREATE TABLE student (
    id BIGINT NOT NULL AUTO_INCREMENT,
    user_id BIGINT NOT NULL,
    student_no VARCHAR(30) NOT NULL,
    gender VARCHAR(10) NOT NULL,
    class_group_id BIGINT NOT NULL,
    enrollment_year INT NOT NULL,
    phone VARCHAR(30),
    email VARCHAR(100),
    status VARCHAR(20) NOT NULL DEFAULT '在读',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_student PRIMARY KEY (id),
    CONSTRAINT uk_student_no UNIQUE (student_no),
    CONSTRAINT uk_student_user UNIQUE (user_id),
    CONSTRAINT fk_student_user FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_student_class FOREIGN KEY (class_group_id) REFERENCES class_group (id)
);

CREATE TABLE course (
    id BIGINT NOT NULL AUTO_INCREMENT,
    code VARCHAR(30) NOT NULL,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(20) NOT NULL,
    credits DECIMAL(3,1) NOT NULL,
    hours INT NOT NULL,
    college VARCHAR(100) NOT NULL,
    description VARCHAR(500),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_course PRIMARY KEY (id),
    CONSTRAINT uk_course_code UNIQUE (code)
);

CREATE TABLE course_offering (
    id BIGINT NOT NULL AUTO_INCREMENT,
    course_id BIGINT NOT NULL,
    teacher_id BIGINT NOT NULL,
    class_group_id BIGINT NOT NULL,
    semester VARCHAR(20) NOT NULL,
    schedule VARCHAR(80),
    location VARCHAR(80),
    capacity INT NOT NULL DEFAULT 60,
    regular_weight DECIMAL(4,2) NOT NULL DEFAULT 0.30,
    grade_status VARCHAR(20) NOT NULL DEFAULT 'DRAFT',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_course_offering PRIMARY KEY (id),
    CONSTRAINT uk_offering_unique UNIQUE (course_id, class_group_id, semester),
    CONSTRAINT fk_offering_course FOREIGN KEY (course_id) REFERENCES course (id),
    CONSTRAINT fk_offering_teacher FOREIGN KEY (teacher_id) REFERENCES teacher (id),
    CONSTRAINT fk_offering_class FOREIGN KEY (class_group_id) REFERENCES class_group (id)
);

CREATE TABLE enrollment (
    id BIGINT NOT NULL AUTO_INCREMENT,
    offering_id BIGINT NOT NULL,
    student_id BIGINT NOT NULL,
    regular_score DECIMAL(5,1),
    exam_score DECIMAL(5,1),
    final_score DECIMAL(5,1),
    grade_point DECIMAL(3,2),
    letter_grade VARCHAR(4),
    remark VARCHAR(255),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME,
    CONSTRAINT pk_enrollment PRIMARY KEY (id),
    CONSTRAINT uk_enrollment_student UNIQUE (offering_id, student_id),
    CONSTRAINT fk_enrollment_offering FOREIGN KEY (offering_id) REFERENCES course_offering (id),
    CONSTRAINT fk_enrollment_student FOREIGN KEY (student_id) REFERENCES student (id)
);

CREATE INDEX idx_student_class ON student (class_group_id);
CREATE INDEX idx_teacher_major ON teacher (major_id);
CREATE INDEX idx_class_major ON class_group (major_id);
CREATE INDEX idx_offering_term ON course_offering (semester);
CREATE INDEX idx_offering_teacher ON course_offering (teacher_id);
CREATE INDEX idx_offering_class ON course_offering (class_group_id);
CREATE INDEX idx_enrollment_student ON enrollment (student_id);
CREATE INDEX idx_enrollment_offering ON enrollment (offering_id);
