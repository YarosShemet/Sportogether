FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SPORTOGETHER_DATABASE_URL=sqlite:////data/sportogether.db

WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .

# Never run the app as root; /data holds the SQLite file (mount a volume there).
RUN useradd --create-home app && mkdir /data && chown app /data
USER app

EXPOSE 8000
CMD ["uvicorn", "sportogether.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
