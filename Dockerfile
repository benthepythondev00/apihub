FROM python:3.12-slim

WORKDIR /app
COPY server.py catalogue.json ./

ENV APIHUB_API_KEY=""
ENTRYPOINT ["python", "/app/server.py"]
