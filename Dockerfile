FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY lab lab
USER nobody
STOPSIGNAL SIGINT
CMD ["python", "-m", "flask", "--app", "lab", "run", "--host", "0.0.0.0"]
