# 빠른 시작 가이드

## 빠른 시작 (권장)

**통합 실행 스크립트 사용:**

```bash
# 프로젝트 루트 디렉토리로 이동
cd "/Users/soonjaekim/Desktop/ Algo-Trading"

# 통합 실행 스크립트 실행
./start.sh
```

이 스크립트는 다음을 자동으로 수행합니다:
- Python 가상환경 생성 (없는 경우)
- Python 패키지 설치
- Node.js 패키지 설치
- 백엔드 서버 시작 (포트 8234)
- 프론트엔드 서버 시작 (포트 3654)

서버가 시작되면:
- 프론트엔드: http://localhost:3654
- 백엔드 API: http://localhost:8234
- API 문서: http://localhost:8234/docs

---

## 수동 실행 방법

### 1단계: 백엔드 설정 및 실행

```bash
# 프로젝트 루트 디렉토리로 이동
cd "/Users/soonjaekim/Desktop/ Algo-Trading"

# Python 가상환경 생성 (선택사항이지만 권장)
python3 -m venv venv
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

# 백엔드 서버 실행
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8234
```

또는 실행 스크립트 사용:
```bash
./start_backend.sh
```

백엔드가 성공적으로 실행되면:
- API 서버: http://localhost:8234
- API 문서: http://localhost:8234/docs

### 2단계: 프론트엔드 설정 및 실행

새 터미널 창에서:

```bash
# 프론트엔드 디렉토리로 이동
cd "/Users/soonjaekim/Desktop/ Algo-Trading/frontend"

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

프론트엔드가 성공적으로 실행되면:
- 웹 애플리케이션: http://localhost:3654

## 3단계: 사용하기

1. 브라우저에서 http://localhost:3654 접속
2. 왼쪽 패널에서 원하는 전략 선택
3. Symbol 입력란에 주식 심볼 입력 (예: AAPL, TSLA, MSFT)
4. Period 선택 (예: 1y)
5. "Fetch Data" 버튼 클릭
6. 데이터 로딩 완료 후 "Run Backtest" 버튼 클릭
7. 결과 확인:
   - 성과 지표 카드
   - 자산 곡선 차트
   - 거래 내역 테이블

## 문제 해결

### 백엔드 연결 오류
- 백엔드가 실행 중인지 확인: http://localhost:8234
- 프론트엔드 `.env.local` 파일 확인 (없으면 생성):
  ```
  NEXT_PUBLIC_API_URL=http://localhost:8234
  ```
- 통합 실행 스크립트(`./start.sh`)를 사용하면 자동으로 설정됩니다.

### Python 패키지 설치 오류
- Python 버전 확인: `python3 --version` (3.8 이상 필요)
- pip 업그레이드: `pip install --upgrade pip`

### Node.js 패키지 설치 오류
- Node.js 버전 확인: `node --version` (18 이상 권장)
- npm 캐시 클리어: `npm cache clean --force`

### 데이터 수집 실패
- 주식 심볼이 올바른지 확인 (대문자 권장)
- 인터넷 연결 확인
- Yahoo Finance 서비스 상태 확인

## 다음 단계

- 다양한 전략 테스트
- 다른 주식 심볼로 백테스트
- 기간 변경하여 성과 비교
- API 문서에서 직접 API 테스트: http://localhost:8234/docs

