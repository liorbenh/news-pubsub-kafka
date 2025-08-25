FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py .
COPY .env* ./
RUN mkdir -p /app/data_cache \
	&& python -c "from sklearn.datasets import fetch_20newsgroups; fetch_20newsgroups(subset='all', data_home='/app/data_cache')"

# Unified entrypoint: run main.py directly, pass flags via CMD or entrypoint
CMD ["python", "main.py"]