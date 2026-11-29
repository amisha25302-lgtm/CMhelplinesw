# Executive CM Helpline Dashboard
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and sanitized database
COPY app.py charts.py data_loader.py i18n.py ./
COPY .streamlit/ .streamlit/
COPY data/chhattisgarh_actual_33_districts.geojson data/
COPY data/chhattisgarh_actual_state_boundary.geojson data/
COPY data/cm_helpline_data.parquet data/

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
