FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends chromium chromium-driver \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /tests
RUN pip install --no-cache-dir selenium==4.34.2 pytest==8.4.1
COPY test_app.py .
CMD ["pytest", "-v", "test_app.py", "--junitxml=reports/report.xml"]
