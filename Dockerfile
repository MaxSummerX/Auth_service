FROM python:3.13-slim

WORKDIR /app

RUN groupadd -r appuser && useradd -r -g appuser -m appuser

COPY pyproject.toml uv.lock ./
RUN pip install uv

COPY app ./app
COPY scripts ./scripts
COPY alembic.ini ./

RUN chown -R appuser:appuser /app /home/appuser

USER appuser
RUN uv sync --frozen

ENV PYTHONUNBUFFERED=1
EXPOSE 8000

CMD ["bash", "scripts/entrypoint.sh"]
