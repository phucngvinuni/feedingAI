# 🚀 MOBINET AI - HƯỚNG DẪN CÀI ĐẶT CHO KHÁCH HÀNG

> **Cực kỳ đơn giản:** Chỉ cần Docker, không cần build gì cả!

---

## ⚡ CÀI ĐẶT - CHỈ 3 BƯỚC

### Bước 1: Cài Docker và NVIDIA Support (Chỉ làm 1 lần)

```bash
# Cài Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Cài NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | \
  sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker

# Khởi động lại hoặc logout/login
sudo reboot
```

---

### Bước 2: Tải Images và Files

```bash
# Tạo thư mục làm việc
mkdir -p ~/mobinet-ai
cd ~/mobinet-ai

# Download file docker-compose từ GitHub
# (Link sẽ được cung cấp bởi team)
wget https://raw.githubusercontent.com/your-username/mobinet-ai/main/docker-compose.ghcr.yml

# Copy file model vào thư mục này
# fish_feeding_cnnlstm_best.keras (sẽ được gửi riêng)

# Pull Docker images từ GitHub Container Registry
docker-compose -f docker-compose.ghcr.yml pull
```

**⏱️ Thời gian:** 5-10 phút (tùy tốc độ mạng)

---

### Bước 3: Khởi động hệ thống

```bash
# Khởi động
docker-compose -f docker-compose.ghcr.yml up -d

# Kiểm tra containers đang chạy
docker-compose -f docker-compose.ghcr.yml ps

# Kiểm tra API
curl http://localhost:8001/health
```

**✅ XONG! Hệ thống đã chạy!**

---

## 📊 XEM KẾT QUẢ

```bash
# Xem logs
docker-compose -f docker-compose.ghcr.yml logs -f

# Xem logs của một service
docker-compose -f docker-compose.ghcr.yml logs -f vision-api

# Xem kết quả dự đoán
tail -f logs/prediction_data_tank1.csv

# Xem GPU
watch -n 1 nvidia-smi
```

---

## 🔄 QUẢN LÝ HỆ THỐNG

```bash
# Dừng hệ thống
docker-compose -f docker-compose.ghcr.yml down

# Khởi động lại
docker-compose -f docker-compose.ghcr.yml up -d

# Restart một service
docker-compose -f docker-compose.ghcr.yml restart vision-api

# Cập nhật (khi có version mới)
docker-compose -f docker-compose.ghcr.yml pull
docker-compose -f docker-compose.ghcr.yml up -d
```

---

## ❓ XỬ LÝ SỰ CỐ

### GPU không hoạt động:
```bash
# Kiểm tra driver
nvidia-smi

# Khởi động lại Docker
sudo systemctl restart docker
```

### Không pull được images:
```bash
# Kiểm tra internet
ping github.com

# Thử pull thủ công
docker pull ghcr.io/your-username/mobinet-vision-api:latest
```

### Port 8001 bị chiếm:
```bash
# Tìm process
sudo lsof -i :8001

# Kill process
sudo kill -9 <PID>
```

---

## 💡 LƯU Ý

- ⚠️ **Lần đầu:** Cần cài Docker và NVIDIA Toolkit (bước 1)
- ⚠️ **Lần sau:** Chỉ cần pull và run (bước 2-3)
- ⚠️ **Không cần build:** Images đã build sẵn trên GitHub
- ⚠️ **Không cần cài Python:** Mọi thứ trong Docker

---

## 📞 HỖ TRỢ

- 📧 Email: support@mobinet.vn
- 📱 Hotline: 0123-456-789

---

**🎉 Đơn giản phải không? Chỉ pull và chạy!**

Mobinet AI Team  
Version 3.0 - December 7, 2025
