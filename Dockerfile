FROM python:3.11-slim

# System deps
RUN apt-get update && apt-get install -y \
    gcc \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps dulu (layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy seluruh project
COPY . .

# Buat direktori yang dibutuhkan
RUN mkdir -p templates/docx static/css static/js tmp

# Generate DOCX template saat build
RUN python scripts/create_templates.py

EXPOSE 8010

CMD ["gunicorn", "app.main:app", \
     "--worker-class", "uvicorn.workers.UvicornWorker", \
     "--workers", "2", \
     "--bind", "0.0.0.0:8010", \
     "--timeout", "120", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
