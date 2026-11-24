FROM python:3.10-slim
WORKDIR /app
COPY pyproject.toml ./
COPY apps ./apps
COPY qualityfabric ./qualityfabric
RUN pip install --no-cache-dir .[postgres]
ENV DATABASE_URL=postgresql+psycopg://quality:quality@db:5432/qualityfabric
ENV DEMO_API_KEY=demo-local-key
EXPOSE 8000
CMD ["uvicorn","apps.demo_crm.main:app","--host","0.0.0.0","--port","8000"]
