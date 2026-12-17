FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install -r requirements.txt
COPY app.py gemini.py logging_setup.py ./
RUN useradd --create-home ninja
USER ninja
ENV PORT=5001
EXPOSE 5001
# Long timeout: a 4-week plan can take Gemini a minute or more.
CMD gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 150
