# Main image: website + React UI + Flask API + Celery worker/beat (same code, different start command).
# Build context is the SocialNinja folder (one level up), so the website can be included:
#   docker build -f wep--app/Dockerfile ..    (docker-compose.yml already does this)

# 1) Build the React app
FROM node:22-alpine AS web
WORKDIR /web
COPY wep--app/frontend/package.json wep--app/frontend/package-lock.json ./
RUN npm ci
COPY wep--app/frontend/ ./
RUN npm run build

# 2) Python runtime
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app/backend
COPY wep--app/backend/requirements.txt ./
RUN pip install -r requirements.txt
COPY wep--app/backend/ ./
COPY wep--app/ai-service/ /app/ai-service/
COPY website/ /app/website/
COPY --from=web /web/dist /app/frontend/dist
RUN useradd --create-home ninja && chown -R ninja /app
USER ninja
ENV PORT=5000 WEBSITE_DIR=/app/website
EXPOSE 5000
CMD gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 30
