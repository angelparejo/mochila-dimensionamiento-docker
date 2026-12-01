FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/mpl \
    HYPOTHESIS_STORAGE_DIRECTORY=/tmp/hypothesis

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# Usuario sin privilegios (uid 1000), igual que en docker-compose.yml
RUN useradd -u 1000 -m auditor && chown -R auditor /app
USER auditor

CMD ["bash", "run_all.sh"]
