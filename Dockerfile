FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src src
COPY data data
COPY web web
RUN useradd --create-home app
USER app
# One proxy (the hosting platform's) sits in front of the app.
ENV PORT=8000 TRUSTED_PROXY_HOPS=1
CMD ["sh", "-c", "exec uvicorn web:app --app-dir src --host 0.0.0.0 --port $PORT"]
