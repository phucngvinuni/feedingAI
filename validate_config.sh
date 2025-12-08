#!/bin/bash
# validate_config.sh - Script kiểm tra cấu hình trước khi deploy

set -e

echo "=========================================="
echo "  MOBINET AI - Configuration Validator"
echo "=========================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

ERRORS=0
WARNINGS=0

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${RED}[ERROR]${NC} File .env không tồn tại!"
    echo "Vui lòng copy từ .env.example: cp .env.example .env"
    exit 1
else
    echo -e "${GREEN}[OK]${NC} File .env tồn tại"
fi

# Source .env file
source .env

echo ""
echo "--- Kiểm Tra Cấu Hình Cơ Bản ---"

# Check NUM_TANKS
if [ -z "$NUM_TANKS" ]; then
    echo -e "${RED}[ERROR]${NC} NUM_TANKS không được đặt trong .env"
    ERRORS=$((ERRORS + 1))
elif [ "$NUM_TANKS" -lt 1 ]; then
    echo -e "${RED}[ERROR]${NC} NUM_TANKS phải >= 1 (hiện tại: $NUM_TANKS)"
    ERRORS=$((ERRORS + 1))
else
    echo -e "${GREEN}[OK]${NC} NUM_TANKS = $NUM_TANKS"
fi

# Check ThingsBoard config
if [ -z "$THINGSBOARD_HOST" ]; then
    echo -e "${YELLOW}[WARNING]${NC} THINGSBOARD_HOST không được đặt, sử dụng mặc định"
    WARNINGS=$((WARNINGS + 1))
else
    echo -e "${GREEN}[OK]${NC} THINGSBOARD_HOST = $THINGSBOARD_HOST"
fi

echo ""
echo "--- Kiểm Tra Cấu Hình Từng Bể ---"

for i in $(seq 1 $NUM_TANKS); do
    echo ""
    echo "Tank $i:"
    
    # Get variables
    TANK_ID_VAR="TANK${i}_ID"
    RTSP_URL_VAR="TANK${i}_RTSP_URL"
    TOKEN_VAR="DEVICE_TOKEN_TANK${i}"
    STATUS_FILE_VAR="TANK${i}_STATUS_FILE"
    
    TANK_ID="${!TANK_ID_VAR}"
    RTSP_URL="${!RTSP_URL_VAR}"
    TOKEN="${!TOKEN_VAR}"
    STATUS_FILE="${!STATUS_FILE_VAR}"
    
    # Check TANK_ID
    if [ -z "$TANK_ID" ]; then
        echo -e "  ${YELLOW}[WARNING]${NC} ${TANK_ID_VAR} không được đặt, sẽ dùng mặc định 'tank${i}'"
        WARNINGS=$((WARNINGS + 1))
    else
        echo -e "  ${GREEN}[OK]${NC} ${TANK_ID_VAR} = $TANK_ID"
    fi
    
    # Check RTSP URL
    if [ -z "$RTSP_URL" ]; then
        echo -e "  ${RED}[ERROR]${NC} ${RTSP_URL_VAR} không được đặt!"
        ERRORS=$((ERRORS + 1))
    else
        echo -e "  ${GREEN}[OK]${NC} ${RTSP_URL_VAR} = $RTSP_URL"
        
        # Validate RTSP URL format
        if [[ ! "$RTSP_URL" =~ ^rtsp://|^http://|^https:// ]]; then
            echo -e "  ${YELLOW}[WARNING]${NC} URL không bắt đầu bằng rtsp://, http://, hoặc https://"
            WARNINGS=$((WARNINGS + 1))
        fi
    fi
    
    # Check Device Token
    if [ -z "$TOKEN" ]; then
        echo -e "  ${RED}[ERROR]${NC} ${TOKEN_VAR} không được đặt!"
        echo "     Lấy token từ ThingsBoard: Devices -> Tank $i -> Copy access token"
        ERRORS=$((ERRORS + 1))
    else
        TOKEN_LENGTH=${#TOKEN}
        if [ $TOKEN_LENGTH -lt 10 ]; then
            echo -e "  ${RED}[ERROR]${NC} ${TOKEN_VAR} quá ngắn ($TOKEN_LENGTH ký tự)"
            ERRORS=$((ERRORS + 1))
        else
            echo -e "  ${GREEN}[OK]${NC} ${TOKEN_VAR} = ${TOKEN:0:10}...${TOKEN: -4} (${TOKEN_LENGTH} chars)"
        fi
    fi
    
    # Check Status File
    if [ -z "$STATUS_FILE" ]; then
        echo -e "  ${YELLOW}[WARNING]${NC} ${STATUS_FILE_VAR} không được đặt, dùng mặc định"
        WARNINGS=$((WARNINGS + 1))
    else
        echo -e "  ${GREEN}[OK]${NC} ${STATUS_FILE_VAR} = $STATUS_FILE"
    fi
done

echo ""
echo "--- Kiểm Tra GPU Configuration ---"

if [ -z "$GPU_DEVICE_ID" ]; then
    echo -e "${YELLOW}[WARNING]${NC} GPU_DEVICE_ID không được đặt, sẽ dùng GPU đầu tiên"
    WARNINGS=$((WARNINGS + 1))
else
    echo -e "${GREEN}[OK]${NC} GPU_DEVICE_ID = $GPU_DEVICE_ID"
fi

if command -v nvidia-smi &> /dev/null; then
    echo -e "${GREEN}[OK]${NC} nvidia-smi command khả dụng"
    echo ""
    echo "GPU Information:"
    nvidia-smi --query-gpu=index,name,memory.total,memory.used --format=csv,noheader
else
    echo -e "${RED}[ERROR]${NC} nvidia-smi không tìm thấy!"
    echo "     Vui lòng cài đặt NVIDIA drivers"
    ERRORS=$((ERRORS + 1))
fi

echo ""
echo "--- Kiểm Tra Docker ---"

if command -v docker &> /dev/null; then
    echo -e "${GREEN}[OK]${NC} Docker đã cài đặt"
    docker --version
else
    echo -e "${RED}[ERROR]${NC} Docker chưa được cài đặt!"
    ERRORS=$((ERRORS + 1))
fi

if command -v docker-compose &> /dev/null; then
    echo -e "${GREEN}[OK]${NC} Docker Compose đã cài đặt"
    docker-compose --version
else
    echo -e "${RED}[ERROR]${NC} Docker Compose chưa được cài đặt!"
    ERRORS=$((ERRORS + 1))
fi

# Check NVIDIA Container Toolkit
if docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi &> /dev/null; then
    echo -e "${GREEN}[OK]${NC} NVIDIA Container Toolkit hoạt động"
else
    echo -e "${RED}[ERROR]${NC} NVIDIA Container Toolkit không hoạt động!"
    echo "     Vui lòng cài đặt: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html"
    ERRORS=$((ERRORS + 1))
fi

echo ""
echo "=========================================="
echo "  KẾT QUẢ KIỂM TRA"
echo "=========================================="

if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}✓ PASS${NC} - Không có lỗi nghiêm trọng"
    if [ $WARNINGS -gt 0 ]; then
        echo -e "${YELLOW}! CẢNH BÁO${NC} - Có $WARNINGS cảnh báo (không chặn deploy)"
    fi
    echo ""
    echo "Bạn có thể triển khai hệ thống bằng lệnh:"
    echo "  docker-compose -f docker-compose.ghcr.yml pull"
    echo "  docker-compose -f docker-compose.ghcr.yml up -d"
    exit 0
else
    echo -e "${RED}✗ FAIL${NC} - Có $ERRORS lỗi và $WARNINGS cảnh báo"
    echo ""
    echo "Vui lòng sửa các lỗi trước khi deploy!"
    echo "Tham khảo CONFIG_GUIDE.md để biết thêm chi tiết"
    exit 1
fi
