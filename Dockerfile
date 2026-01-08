FROM python:3.12-slim

# 1. Set working directory ke /app (INI KUNCI UTAMA)
WORKDIR /app

# 2. Install dependencies
COPY source/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3. Copy source code ke /app
COPY source/ /app/

# 4. Jalankan aplikasi
ENTRYPOINT ["python", "main.py"]
