FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir flask gunicorn && mkdir -p /data
COPY app.py .
ENV DB_PATH=/data/velora.db
EXPOSE 5000
CMD ["gunicorn", "-b", "0.0.0.0:5000", "--threads", "4", "app:app"]
