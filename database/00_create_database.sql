-- 手动部署时使用：创建数据库（Docker Compose 会自动创建 gradehub 数据库）
CREATE DATABASE IF NOT EXISTS gradehub
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE gradehub;
