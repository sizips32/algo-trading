#!/bin/bash

# 알고리즘 트레이딩 시스템 통합 실행 스크립트
# 가상환경 생성, 백엔드 및 프론트엔드를 자동으로 실행합니다.

# set -e는 주석 처리 (에러 발생 시에도 계속 진행하여 두 서버 모두 시작 시도)
# set -e

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 프로젝트 루트 디렉토리
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
VENV_DIR="$PROJECT_ROOT/venv"

# 포트 설정
BACKEND_PORT=8234
FRONTEND_PORT=3654

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}알고리즘 트레이딩 시스템 시작${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 함수: 프로세스 종료
cleanup() {
    echo ""
    echo -e "${YELLOW}서버를 종료합니다...${NC}"
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    # 포트를 사용하는 모든 프로세스 종료
    lsof -ti:$BACKEND_PORT | xargs kill -9 2>/dev/null || true
    lsof -ti:$FRONTEND_PORT | xargs kill -9 2>/dev/null || true
    echo -e "${GREEN}서버가 종료되었습니다.${NC}"
    exit 0
}

# 종료 시그널 처리
trap cleanup SIGINT SIGTERM

# 1. Python 가상환경 확인 및 생성
echo -e "${BLUE}[1/5] Python 가상환경 확인...${NC}"
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}가상환경이 없습니다. 생성 중...${NC}"
    python3 -m venv "$VENV_DIR"
    echo -e "${GREEN}가상환경이 생성되었습니다.${NC}"
else
    echo -e "${GREEN}가상환경이 이미 존재합니다.${NC}"
fi

# 2. 가상환경 활성화
echo -e "${BLUE}[2/5] 가상환경 활성화...${NC}"
source "$VENV_DIR/bin/activate"

# 3. Python 패키지 설치 확인
echo -e "${BLUE}[3/5] Python 패키지 확인...${NC}"
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo -e "${YELLOW}Python 패키지를 설치합니다...${NC}"
    pip install --upgrade pip setuptools wheel
    pip install -r "$PROJECT_ROOT/requirements.txt"
    echo -e "${GREEN}Python 패키지 설치 완료.${NC}"
else
    echo -e "${GREEN}Python 패키지가 이미 설치되어 있습니다.${NC}"
fi

# 4. Node.js 패키지 확인
echo -e "${BLUE}[4/5] Node.js 패키지 확인...${NC}"
if [ ! -d "$FRONTEND_DIR" ]; then
    echo -e "${RED}프론트엔드 디렉토리를 찾을 수 없습니다: $FRONTEND_DIR${NC}"
    exit 1
fi

if [ ! -f "$FRONTEND_DIR/package.json" ]; then
    echo -e "${RED}package.json을 찾을 수 없습니다: $FRONTEND_DIR/package.json${NC}"
    exit 1
fi

if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
    echo -e "${YELLOW}Node.js 패키지를 설치합니다...${NC}"
    cd "$FRONTEND_DIR"
    npm install
    if [ $? -ne 0 ]; then
        echo -e "${RED}Node.js 패키지 설치 실패${NC}"
        exit 1
    fi
    echo -e "${GREEN}Node.js 패키지 설치 완료.${NC}"
else
    echo -e "${GREEN}Node.js 패키지가 이미 설치되어 있습니다.${NC}"
fi

# 5. 포트 충돌 확인 및 해결
echo -e "${BLUE}[5/5] 포트 확인...${NC}"
if lsof -Pi :$BACKEND_PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo -e "${YELLOW}포트 $BACKEND_PORT가 사용 중입니다. 기존 프로세스를 종료합니다...${NC}"
    lsof -ti:$BACKEND_PORT | xargs kill -9 2>/dev/null || true
    sleep 1
fi

if lsof -Pi :$FRONTEND_PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo -e "${YELLOW}포트 $FRONTEND_PORT가 사용 중입니다. 기존 프로세스를 종료합니다...${NC}"
    lsof -ti:$FRONTEND_PORT | xargs kill -9 2>/dev/null || true
    sleep 1
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}서버 시작${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 6. 백엔드 서버 시작
echo -e "${BLUE}백엔드 서버 시작 중... (포트: $BACKEND_PORT)${NC}"
cd "$BACKEND_DIR"
source "$VENV_DIR/bin/activate"
uvicorn main:app --host 0.0.0.0 --port $BACKEND_PORT --reload > /tmp/backend_$BACKEND_PORT.log 2>&1 &
BACKEND_PID=$!
echo -e "${GREEN}백엔드 서버 시작됨 (PID: $BACKEND_PID)${NC}"
echo -e "  - API: http://localhost:$BACKEND_PORT"
echo -e "  - 문서: http://localhost:$BACKEND_PORT/docs"
echo ""

# 백엔드 서버가 시작될 때까지 대기
echo -e "${YELLOW}백엔드 서버 시작 대기 중...${NC}"
BACKEND_READY=false
for i in {1..30}; do
    if curl -s http://localhost:$BACKEND_PORT/ > /dev/null 2>&1; then
        echo -e "${GREEN}백엔드 서버 준비 완료!${NC}"
        BACKEND_READY=true
        break
    fi
    sleep 1
    if [ $i -eq 30 ]; then
        echo -e "${YELLOW}백엔드 서버가 아직 시작 중입니다. 프론트엔드는 계속 진행합니다.${NC}"
        echo -e "${YELLOW}백엔드 로그: /tmp/backend_$BACKEND_PORT.log${NC}"
    fi
done
echo ""

# 7. 프론트엔드 서버 시작
echo -e "${BLUE}프론트엔드 서버 시작 중... (포트: $FRONTEND_PORT)${NC}"
cd "$FRONTEND_DIR" || {
    echo -e "${RED}프론트엔드 디렉토리를 찾을 수 없습니다: $FRONTEND_DIR${NC}"
    exit 1
}

# Node.js 패키지 확인
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}Node.js 패키지를 설치합니다...${NC}"
    npm install
    if [ $? -ne 0 ]; then
        echo -e "${RED}Node.js 패키지 설치 실패${NC}"
        exit 1
    fi
    echo -e "${GREEN}Node.js 패키지 설치 완료${NC}"
fi

# 프론트엔드 서버 시작
npm run dev > /tmp/frontend_$FRONTEND_PORT.log 2>&1 &
FRONTEND_PID=$!

# 프로세스가 실제로 실행 중인지 확인
sleep 2
if ! kill -0 $FRONTEND_PID 2>/dev/null; then
    echo -e "${RED}프론트엔드 서버 시작 실패. 로그를 확인하세요: /tmp/frontend_$FRONTEND_PORT.log${NC}"
    echo -e "${YELLOW}최근 로그:${NC}"
    tail -20 /tmp/frontend_$FRONTEND_PORT.log 2>/dev/null || echo "로그 파일이 없습니다."
    exit 1
fi

echo -e "${GREEN}프론트엔드 서버 시작됨 (PID: $FRONTEND_PID)${NC}"
echo -e "  - 웹앱: http://localhost:$FRONTEND_PORT"
echo ""

# 프론트엔드 서버가 시작될 때까지 대기
echo -e "${YELLOW}프론트엔드 서버 시작 대기 중...${NC}"
for i in {1..40}; do
    if curl -s http://localhost:$FRONTEND_PORT > /dev/null 2>&1; then
        echo -e "${GREEN}프론트엔드 서버 준비 완료!${NC}"
        break
    fi
    if [ $i -eq 40 ]; then
        echo -e "${YELLOW}프론트엔드 서버가 아직 시작 중입니다. 로그를 확인하세요:${NC}"
        echo -e "${YELLOW}  tail -f /tmp/frontend_$FRONTEND_PORT.log${NC}"
        # 마지막 로그 몇 줄 표시
        echo -e "${BLUE}최근 로그:${NC}"
        tail -10 /tmp/frontend_$FRONTEND_PORT.log 2>/dev/null || echo "로그 파일이 없습니다."
    else
        sleep 1
    fi
done
echo ""

# 8. 완료 메시지
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}모든 서버가 실행 중입니다!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${BLUE}접속 정보:${NC}"
echo -e "  프론트엔드: ${GREEN}http://localhost:$FRONTEND_PORT${NC}"
echo -e "  백엔드 API: ${GREEN}http://localhost:$BACKEND_PORT${NC}"
echo -e "  API 문서:   ${GREEN}http://localhost:$BACKEND_PORT/docs${NC}"
echo ""
echo -e "${YELLOW}서버를 중지하려면 Ctrl+C를 누르세요.${NC}"
echo ""
echo -e "${BLUE}로그 파일:${NC}"
echo -e "  백엔드:   /tmp/backend_$BACKEND_PORT.log"
echo -e "  프론트엔드: /tmp/frontend_$FRONTEND_PORT.log"
echo ""

# 프로세스가 종료될 때까지 대기
wait

