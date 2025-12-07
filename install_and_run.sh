#!/bin/bash

# ============================================================================
# MOBINET AI - ONE-CLICK INSTALLATION SCRIPT
# ============================================================================
# Mục đích: Cài đặt tất cả dependencies và khởi động hệ thống
# Sử dụng: sudo ./install_and_run.sh
# ============================================================================

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   🐟 MOBINET AI - AUTO INSTALLATION SCRIPT          ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════════════════════╝${NC}"
echo ""

# ============================================================================
# STEP 1: CHECK ROOT
# ============================================================================
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}❌ Vui lòng chạy script với sudo:${NC}"
    echo "   sudo ./install_and_run.sh"
    exit 1
fi

echo -e "${BLUE}✓ Running as root${NC}"
echo ""

# ============================================================================
# STEP 2: CHECK GPU
# ============================================================================
echo -e "${YELLOW}📊 Bước 1/5: Kiểm tra GPU NVIDIA...${NC}"

if ! command -v nvidia-smi &> /dev/null; then
    echo -e "${YELLOW}⚠️  NVIDIA Driver chưa cài đặt. Đang cài đặt...${NC}"
    
    apt update
    apt install -y nvidia-driver-535
    
    echo -e "${GREEN}✓ Đã cài NVIDIA Driver${NC}"
    echo -e "${YELLOW}⚠️  CẦN KHỞI ĐỘNG LẠI MÁY!${NC}"
    echo ""
    read -p "Khởi động lại ngay bây giờ? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        reboot
    else
        echo "Vui lòng khởi động lại máy và chạy lại script này."
        exit 0
    fi
else
    echo -e "${GREEN}✓ NVIDIA Driver đã cài đặt${NC}"
    nvidia-smi --query-gpu=name --format=csv,noheader
fi

echo ""

# ============================================================================
# STEP 3: INSTALL DOCKER
# ============================================================================
echo -e "${YELLOW}📦 Bước 2/5: Cài đặt Docker...${NC}"

if ! command -v docker &> /dev/null; then
    echo "Đang tải và cài đặt Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
    
    # Add user to docker group
    if [ -n "$SUDO_USER" ]; then
        usermod -aG docker $SUDO_USER
        echo -e "${GREEN}✓ Đã thêm user vào docker group${NC}"
    fi
    
    echo -e "${GREEN}✓ Docker đã được cài đặt${NC}"
else
    echo -e "${GREEN}✓ Docker đã tồn tại${NC}"
fi

docker --version
echo ""

# ============================================================================
# STEP 4: INSTALL NVIDIA CONTAINER TOOLKIT
# ============================================================================
echo -e "${YELLOW}🐳 Bước 3/5: Cài đặt NVIDIA Container Toolkit...${NC}"

if ! command -v nvidia-ctk &> /dev/null; then
    echo "Đang cài đặt NVIDIA Container Toolkit..."
    
    distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
    curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
    curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
        sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
        tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
    
    apt-get update
    apt-get install -y nvidia-container-toolkit
    
    # Configure Docker
    nvidia-ctk runtime configure --runtime=docker
    systemctl restart docker
    
    echo -e "${GREEN}✓ NVIDIA Container Toolkit đã được cài đặt${NC}"
else
    echo -e "${GREEN}✓ NVIDIA Container Toolkit đã tồn tại${NC}"
fi

# Test GPU in Docker
echo "Testing GPU in Docker..."
if docker run --rm --gpus all nvidia/cuda:12.2.0-base-ubuntu22.04 nvidia-smi &> /dev/null; then
    echo -e "${GREEN}✓ GPU hoạt động trong Docker${NC}"
else
    echo -e "${RED}❌ GPU không hoạt động trong Docker${NC}"
    echo "Vui lòng khởi động lại Docker: systemctl restart docker"
fi

echo ""

# ============================================================================
# STEP 5: CHECK MODEL FILE
# ============================================================================
echo -e "${YELLOW}🤖 Bước 4/5: Kiểm tra file model...${NC}"

MODEL_FILE="fish_feeding_cnnlstm_best.keras"

if [ ! -f "$MODEL_FILE" ]; then
    echo -e "${RED}❌ Không tìm thấy file model: $MODEL_FILE${NC}"
    echo "Vui lòng đặt file model vào thư mục hiện tại."
    exit 1
fi

MODEL_SIZE=$(du -h "$MODEL_FILE" | cut -f1)
echo -e "${GREEN}✓ File model tồn tại ($MODEL_SIZE)${NC}"
echo ""

# ============================================================================
# STEP 6: START DOCKER CONTAINERS
# ============================================================================
echo -e "${YELLOW}🚀 Bước 5/5: Khởi động hệ thống...${NC}"

# Check if docker-compose file exists
if [ ! -f "docker-compose.yml" ]; then
    echo -e "${RED}❌ Không tìm thấy docker-compose.yml${NC}"
    exit 1
fi

# Stop old containers if exist
echo "Dừng containers cũ (nếu có)..."
docker-compose down 2>/dev/null || true

# Pull/Build images
echo "Đang build Docker images (có thể mất 5-10 phút)..."
docker-compose build

# Start containers
echo "Khởi động containers..."
docker-compose up -d

echo ""
echo -e "${GREEN}✓ Hệ thống đã khởi động!${NC}"
echo ""

# ============================================================================
# STEP 7: VERIFY
# ============================================================================
echo -e "${YELLOW}🔍 Kiểm tra hệ thống...${NC}"
sleep 5

# Check containers
echo ""
echo "Containers đang chạy:"
docker-compose ps

# Check API health
echo ""
echo "Kiểm tra Vision API..."
sleep 10

if curl -f http://localhost:8001/health &> /dev/null; then
    echo -e "${GREEN}✓ Vision API hoạt động bình thường${NC}"
else
    echo -e "${YELLOW}⚠️  Vision API chưa sẵn sàng, vui lòng chờ thêm vài giây${NC}"
fi

echo ""
echo -e "${GREEN}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║            ✅ CÀI ĐẶT HOÀN TẤT!                      ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}📊 Các lệnh hữu ích:${NC}"
echo ""
echo "  • Xem logs:"
echo "    docker-compose logs -f"
echo ""
echo "  • Xem logs của một service:"
echo "    docker-compose logs -f vision-api"
echo ""
echo "  • Xem GPU usage:"
echo "    watch -n 1 nvidia-smi"
echo ""
echo "  • Dừng hệ thống:"
echo "    docker-compose down"
echo ""
echo "  • Khởi động lại:"
echo "    docker-compose restart"
echo ""
echo -e "${BLUE}📝 File kết quả:${NC}"
echo "  • prediction_data_tank1.csv"
echo "  • prediction_data_tank2.csv"
echo "  • live_behavior_status_tank1.json"
echo "  • live_behavior_status_tank2.json"
echo ""
echo -e "${GREEN}🎉 Hệ thống AI đang chạy và phát hiện hành vi cá!${NC}"
echo ""

# Switch back to normal user if sudo was used
if [ -n "$SUDO_USER" ]; then
    echo -e "${YELLOW}💡 Tip: Lần sau có thể chạy docker không cần sudo:${NC}"
    echo "   Đăng xuất và đăng nhập lại để áp dụng docker group"
fi

echo ""
