.PHONY: dev down logs test-backend test-frontend lint migrate makemigrations build deploy

# 启动开发环境
dev:
	docker compose up --build

# 停止开发环境
down:
	docker compose down

# 查看日志
logs:
	docker compose logs -f

# 后端测试
test-backend:
	cd backend && pip install -r requirements/dev.txt && pytest tests/ -v

# 前端测试
test-frontend:
	cd frontend && pnpm test:unit

# 代码格式化
lint:
	cd backend && ruff format app/ tests/ && ruff check app/ tests/ --fix
	cd frontend && pnpm lint --fix

# 数据库迁移
migrate:
	cd backend && alembic upgrade head

# 创建迁移
makemigrations:
	cd backend && alembic revision --autogenerate -m "$(msg)"

# 生产构建
build:
	docker compose -f docker-compose.yml -f docker-compose.prod.yml build

# 生产部署
deploy:
	docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
