run:
	@uvicorn workout_api.main:app --reload

# create-migrations:
# 	@PYTHONPATH=$PYTHONPATH:$(pwd) alembic revision --autogenerate -m $(d)

# run-migrations:
# 	@PYTHONPATH=$PYTHONPATH:$(pwd) alembic upgrade head

.PHONY: create-migrations run-migrations

create-migrations:
	alembic revision --autogenerate -m "$(d)"

run-migrations:
	alembic upgrade head