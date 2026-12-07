FROM python:3.12-slim
WORKDIR /app
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ .
EXPOSE 8888
CMD ["gunicorn", "-b", "0.0.0.0:8888", "-k", "gthread", "--threads", "16", "-w", "1", "--timeout", "0", "app:app"]
