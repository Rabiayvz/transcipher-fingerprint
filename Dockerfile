FROM python:3.10-slim

# TenSEAL ve FHE için gerekli sistem paketleri
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    python3-dev \
    libgmp-dev \
    git \
    wget \
    libgl1-mesa-dev \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Requirements'ı kopyala ve yükle
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# TenSEAL'ı ayrı olarak yükle (daha stabil)
RUN pip install --no-cache-dir tenseal==0.3.14

# Tüm proje dosyalarını kopyala
COPY . .

# Flask portu
EXPOSE 5000

# Sunucuyu başlat
CMD ["python", "-m", "server.api_server"]