FROM python:3.12-slim

WORKDIR /application

RUN pip install --no-cache-dir poetry

COPY poetry.lock pyproject.toml .

RUN poetry config virtualenvs.create false \
    && poetry install --only main --no-interaction --no-ansi

COPY . .

CMD ["sh", "-c", "alembic -c application/alembic.ini upgrade head && uvicorn application.main:app --host 0.0.0.0 --port 3535"]