FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements first for caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Download NLTK data at build time
RUN python -c "import nltk; import os; d=os.path.join('/app','nltk_data'); os.makedirs(d,exist_ok=True); nltk.download('punkt',download_dir=d); nltk.download('punkt_tab',download_dir=d); nltk.download('stopwords',download_dir=d)"

# Expose port
EXPOSE 7860

# Run with gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:7860", "--workers", "2", "--timeout", "120", "app:app"]
