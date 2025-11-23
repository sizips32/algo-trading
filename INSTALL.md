# 설치 가이드

## 시스템 요구사항

- Python 3.12 이상 (3.13 지원)
- Node.js 18 이상
- npm 또는 yarn

## 단계별 설치

### 1. 프로젝트 클론 및 이동

```bash
cd "/Users/soonjaekim/Desktop/ Algo-Trading"
```

### 2. Python 가상환경 생성 (권장)

```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. Python 패키지 설치

```bash
# pip 업그레이드
pip install --upgrade pip setuptools wheel

# 의존성 설치
pip install -r requirements.txt
```

**중요:** Python 3.13을 사용하는 경우, `requirements.txt`가 최신 호환 버전으로 업데이트되어 있습니다.

### 4. Node.js 패키지 설치

```bash
cd frontend
npm install
```

### 5. 환경 변수 설정 (선택사항)

프론트엔드 `.env.local` 파일 생성:

```bash
cd frontend
cp .env.local.example .env.local
```

`.env.local` 파일 내용:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 설치 확인

### 백엔드 확인

```bash
cd backend
source ../venv/bin/activate
python3 -c "from services.data_fetcher import DataFetcher; print('백엔드 모듈 OK')"
```

### 프론트엔드 확인

```bash
cd frontend
npm run build  # 빌드 테스트
```

## 일반적인 문제 해결

### pandas 설치 오류

**증상:** `error: subprocess-exited-with-error` 또는 `_PyLong_AsByteArray` 관련 오류

**해결:**
```bash
# 가상환경 활성화
source venv/bin/activate

# 최신 pandas 설치
pip install --upgrade pandas numpy
```

### pydantic-core 빌드 오류

**증상:** `Failed building wheel for pydantic-core`

**해결:**
```bash
# 최신 pydantic 설치
pip install --upgrade pydantic pydantic-core
```

### pandas-ta 버전 오류

**증상:** `ERROR: Could not find a version that satisfies the requirement pandas-ta==0.3.14b0`

**해결:**
`requirements.txt`가 이미 최신 버전(`>=0.4.67b0`)으로 업데이트되어 있습니다. 다시 설치:

```bash
pip install -r requirements.txt --upgrade
```

## 완료 확인

모든 설치가 완료되면:

1. **백엔드 실행:**
   ```bash
   cd backend
   source ../venv/bin/activate
   uvicorn main:app --reload
   ```

2. **프론트엔드 실행 (새 터미널):**
   ```bash
   cd frontend
   npm run dev
   ```

3. 브라우저에서 `http://localhost:3000` 접속

## 추가 도움말

문제가 지속되면:
- Python 버전 확인: `python3 --version`
- pip 버전 확인: `pip --version`
- 가상환경 활성화 확인: 터미널 프롬프트에 `(venv)` 표시 확인

