FROM python:3.13-slim
WORKDIR /app
COPY transform.py .
USER nobody
CMD ["python", "transform.py"]
