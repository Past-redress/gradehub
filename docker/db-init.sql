-- MySQL 容器初始化入口。
-- 官方 MySQL 命令行客户端默认字符集可能不是 utf8mb4，直接导入中文 SQL 会产生双编码。
-- 先固定会话字符集，再按顺序执行建库、建表和测试数据脚本。
SET NAMES utf8mb4;

SOURCE /docker-entrypoint-initdb.d/sql/00_create_database.sql;
SOURCE /docker-entrypoint-initdb.d/sql/01_schema.sql;
SOURCE /docker-entrypoint-initdb.d/sql/02_data.sql;
