FROM apache/flink:1.18-scala_2.12

# Set working directory
WORKDIR /opt/flink

# Copy requirements first (for better caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Set entry point to run the pipeline
ENTRYPOINT ["python", "flink/jobs/sql_anomaly_pipeline.py"]