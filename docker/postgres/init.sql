-- PostgreSQL 初始化脚本
-- 为青心·课堂创建必要的扩展

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 授权
GRANT ALL PRIVILEGES ON DATABASE edu_platform TO edu;
