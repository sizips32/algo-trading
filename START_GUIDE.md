# 시작 가이드

## 빠른 시작

```bash
./start.sh
```

이 명령어 하나로 모든 것이 자동으로 설정되고 실행됩니다.

## 스크립트가 자동으로 수행하는 작업

1. ✅ Python 가상환경 생성 (없는 경우)
2. ✅ Python 패키지 설치
3. ✅ Node.js 패키지 설치
4. ✅ 포트 충돌 해결 (8234, 3654)
5. ✅ 백엔드 서버 시작 (포트 8234)
6. ✅ 프론트엔드 서버 시작 (포트 3654)

## 접속 정보

스크립트 실행 후:

- **프론트엔드**: http://localhost:3654
- **백엔드 API**: http://localhost:8234
- **API 문서**: http://localhost:8234/docs

## 문제 해결

### 프론트엔드가 시작되지 않는 경우

1. **로그 확인:**
   ```bash
   tail -f /tmp/frontend_3654.log
   ```

2. **포트 확인:**
   ```bash
   lsof -i:3654
   ```

3. **수동 실행 테스트:**
   ```bash
   cd frontend
   npm run dev
   ```

### 백엔드가 시작되지 않는 경우

1. **로그 확인:**
   ```bash
   tail -f /tmp/backend_8234.log
   ```

2. **포트 확인:**
   ```bash
   lsof -i:8234
   ```

3. **수동 실행 테스트:**
   ```bash
   cd backend
   source ../venv/bin/activate
   uvicorn main:app --reload --host 0.0.0.0 --port 8234
   ```

## 서버 종료

터미널에서 `Ctrl+C`를 누르면 모든 서버가 자동으로 종료됩니다.

## 개별 서버 실행

### 백엔드만 실행
```bash
./start_backend.sh
```

### 프론트엔드만 실행
```bash
./start_frontend.sh
```

