# 알고리즘 트레이딩 시스템

Yahoo Finance API를 활용한 기술적 분석 및 머신러닝 기반 알고리즘 트레이딩 백테스팅 시스템입니다.

## 기능

- 📊 Yahoo Finance 일일 가격 데이터 수집
- 📈 기술적 분석 지표 계산 (RSI, MACD, 이동평균, 볼린저 밴드 등)
- 🤖 머신러닝 기반 트레이딩 전략 (Random Forest)
- 🔄 백테스팅 엔진
- 📉 실시간 성과 분석 및 시각화
- 📋 거래 내역 추적

## 구현된 전략

1. **이동평균선 교차 전략** - 단기/장기 이동평균선 교차를 이용한 매매
2. **RSI 전략** - 상대강도지수를 이용한 과매수/과매도 구간 매매
3. **MACD 전략** - MACD와 시그널선 교차를 이용한 매매
4. **머신러닝 전략** - Random Forest를 이용한 예측 기반 매매
5. **복합 전략** - 여러 전략을 결합한 신호 생성

## 프로젝트 구조

```
Algo-Trading/
├── backend/                    # FastAPI 백엔드
│   ├── main.py                 # API 서버
│   └── services/               # 비즈니스 로직
│       ├── data_fetcher.py     # 데이터 수집
│       ├── technical_analysis.py # 기술적 분석
│       ├── strategies.py       # 트레이딩 전략
│       └── backtester.py        # 백테스팅 엔진
├── frontend/                   # Next.js 프론트엔드
│   ├── app/                    # Next.js 앱 라우터
│   ├── components/             # React 컴포넌트
│   └── lib/                    # 유틸리티 함수
├── requirements.txt            # Python 의존성
└── README.md
```

## 설치 및 실행

### 1. 백엔드 설정

```bash
# Python 가상환경 생성 (권장)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
cd backend
pip install -r ../requirements.txt

# 서버 실행
uvicorn main:app --reload --host 0.0.0.0 --port 8234
```

또는 실행 스크립트 사용 (포트 충돌 자동 해결):
```bash
./start_backend.sh
```

**또는 통합 실행 스크립트 사용 (권장):**
```bash
./start.sh
```

이 스크립트는 가상환경 생성, 패키지 설치, 백엔드 및 프론트엔드를 자동으로 실행합니다.

백엔드는 `http://localhost:8234`에서 실행됩니다.

### 2. 프론트엔드 설정

```bash
# 새 터미널에서
cd frontend

# 의존성 설치
npm install

# 환경 변수 설정 (선택사항)
cp .env.local.example .env.local
# .env.local 파일에서 API URL 확인

# 개발 서버 실행
npm run dev
```

프론트엔드는 `http://localhost:3654`에서 실행됩니다.

**통합 실행 (권장):**
```bash
./start.sh
```

이 명령어 하나로 모든 서버가 자동으로 시작됩니다.

## 사용 방법

1. **전략 선택**: 왼쪽 패널에서 원하는 트레이딩 전략을 선택합니다.
2. **데이터 수집**: 
   - Symbol 입력란에 주식 심볼을 입력합니다 (예: AAPL, TSLA, MSFT)
   - Period 드롭다운에서 기간을 선택합니다 (1일, 1개월, 1년 등)
   - "Fetch Data" 버튼을 클릭하여 데이터를 가져옵니다.
3. **백테스트 실행**: "Run Backtest" 버튼을 클릭하여 백테스트를 실행합니다.
4. **결과 분석**:
   - 성과 지표 카드에서 총 수익률, 연환산 수익률, 샤프 비율 등을 확인합니다.
   - 자산 곡선 차트에서 시간에 따른 자산 변화를 확인합니다.
   - 거래 내역 테이블에서 모든 매수/매도 거래를 확인합니다.

## 성과 지표 설명

- **총 수익률**: 전체 기간 동안의 수익률
- **연환산 수익률**: 1년 기준으로 환산한 수익률
- **변동성**: 수익률의 표준편차 (위험도)
- **샤프 비율**: 위험 대비 수익률 (1 이상이면 양호)
- **최대 낙폭**: 최고점 대비 최대 하락폭

## 기술 스택

### 백엔드
- FastAPI: 고성능 Python 웹 프레임워크
- yfinance: Yahoo Finance 데이터 수집
- pandas-ta: 기술적 분석 지표 계산
- scikit-learn: 머신러닝 모델

### 프론트엔드
- Next.js 14: React 프레임워크
- TypeScript: 타입 안정성
- Tailwind CSS: 스타일링
- Recharts: 차트 시각화

## 주의사항

- 이 시스템은 교육 및 백테스팅 목적으로 제작되었습니다.
- 실제 거래에 사용하기 전에 충분한 검증이 필요합니다.
- 과거 성과가 미래 수익을 보장하지 않습니다.
- yfinance 라이브러리는 공식 Yahoo Finance API가 아니며, API 키가 필요하지 않습니다.

## 문제 해결

### 패키지 설치 오류 (Python 3.13 호환성)

Python 3.13을 사용하는 경우, 일부 패키지 버전이 호환되지 않을 수 있습니다. `requirements.txt`는 최신 버전을 사용하도록 업데이트되었습니다:

```bash
# 가상환경 활성화
source venv/bin/activate

# pip, setuptools, wheel 업그레이드
pip install --upgrade pip setuptools wheel

# 패키지 설치
pip install -r requirements.txt
```

**주요 변경사항:**
- `pandas>=2.2.0` (Python 3.13 호환)
- `pydantic>=2.6.0` (Python 3.13 호환)
- `pandas-ta>=0.4.67b0` (최신 버전)

### 포트 충돌 오류 (Address already in use)

**증상:** `ERROR: [Errno 48] Address already in use`

**해결 방법:**

1. **자동 해결 (권장):** 통합 실행 스크립트 사용
   ```bash
   ./start.sh
   ```
   이 스크립트는 포트 충돌을 자동으로 해결합니다.

2. **수동 해결:**
   ```bash
   # 포트를 사용하는 프로세스 종료
   lsof -ti:8234 | xargs kill -9  # 백엔드
   lsof -ti:3654 | xargs kill -9  # 프론트엔드
   ```

### 백엔드 연결 오류
- 백엔드가 실행 중인지 확인하세요 (`http://localhost:8234`)
- 프론트엔드의 `.env.local` 파일에서 `NEXT_PUBLIC_API_URL`을 확인하세요.
- 통합 실행 스크립트(`./start.sh`)를 사용하면 자동으로 설정됩니다.

### 데이터 수집 실패
- 주식 심볼이 올바른지 확인하세요 (예: AAPL, TSLA)
- 인터넷 연결을 확인하세요.
- Yahoo Finance 서비스 상태를 확인하세요.

### Python 버전 호환성
- Python 3.12 이상 권장
- Python 3.13 사용 시 최신 패키지 버전 필요

## 라이선스

이 프로젝트는 교육 목적으로 제공됩니다.

# algo-trading
