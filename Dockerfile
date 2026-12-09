FROM python:3-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY clinic/ ./clinic/
COPY main.py ./

CMD ["python", "main.py"]
