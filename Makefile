test:
	docker compose run --rm api python -m pytest tests -q

up:
	docker compose up --build

down:
	docker compose down -v
