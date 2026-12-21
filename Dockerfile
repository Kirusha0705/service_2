FROM python:3.12-slim

WORKDIR /app

RUN pip install poetry  \
    && poetry config virtualenvs.create false

COPY poetry.lock pyproject.toml /app/

RUN poetry install --only main --no-root

COPY . .

EXPOSE 8001

CMD ["uvicorn", "src.app:get_app", "--factory", "--port", "8001", "--host", "0.0.0.0"]