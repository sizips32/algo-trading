#!/bin/bash

# 백엔드 서버 실행 스크립트 (포트 충돌 자동 해결)

cd "$(dirname "$0")/backend" || exit 1

# 가상환경 활성화
if [ -d "../venv" ]; then
  source ../venv/bin/activate
else
  echo "경고: 가상환경을 찾을 수 없습니다. 시스템 Python을 사용합니다."
fi

# 포트 8234가 사용 중이면 프로세스 종료
PORT=8234
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
  echo "포트 $PORT가 이미 사용 중입니다. 기존 프로세스를 종료합니다..."
  lsof -ti:$PORT | xargs kill -9 2>/dev/null
  sleep 2
fi

echo "백엔드 서버를 시작합니다..."
echo "서버 주소: http://localhost:$PORT"
echo "API 문서: http://localhost:$PORT/docs"
echo ""
echo "서버를 중지하려면 Ctrl+C를 누르세요."
echo ""

uvicorn main:app --host 0.0.0.0 --port $PORT --reload
