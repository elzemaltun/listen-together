# Image for the Python backend.
FROM python:3.13-slim

WORKDIR /app

# Install dependencies first: Docker caches this step until requirements.txt changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY audio ./audio

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
