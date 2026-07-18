FROM python:3.12-slim
WORKDIR /app
COPY app.py .
RUN useradd --system --uid 10001 app && rm -f /usr/bin/wget || true
USER 10001
EXPOSE 8080
CMD ["python", "app.py"]
