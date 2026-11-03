# Backend 우선 실행 체크리스트

현재 단계에서는 Frontend를 실행하지 않는다. `backend/compose.yml` 하나로 FastAPI,
Redis가 함께 기동되는지 먼저 검증한다. PostgreSQL과 스키마 등록은 다음 단계에서 한다.

## 1. 환경 파일

```bash
cd backend
cp .env.example .env
```

OpenAI 또는 Gemini를 시험할 때만 해당 API 키를 입력한다. API 키가 없어도 health,
Redis 통계 기능은 검증할 수 있다. DB가 아직 없으므로 메모·대화 저장 API와
`/health/ready`가 실패하는 것은 현재 단계에서는 정상이다.

## 2. 기동

```bash
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

두 서비스가 모두 `healthy`가 되어야 한다.

```text
backend
redis
```

## 3. 기능 검증

```bash
curl http://127.0.0.1:8000/health/live
curl http://127.0.0.1:8000/api/stats
```

Windows PowerShell 예시:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health/live
Invoke-RestMethod http://127.0.0.1:8000/api/stats
```

## 4. 문제 확인

```bash
docker compose ps
docker compose logs backend
docker compose logs redis
```

컨테이너 내부 연결 설정은 다음 값이어야 한다.

```bash
docker compose exec backend printenv REDIS_URL
```

호스트명이 `redis`이면 정상이다. 컨테이너 내부에서 `localhost`나 `127.0.0.1`을
사용하면 Redis 컨테이너에 연결할 수 없다.

## 5. 종료

```bash
docker compose down
```

이 명령은 Redis named volume의 데이터를 보존한다. `down -v`는 개발 데이터를 모두 지우고
처음부터 초기화할 때만 사용한다.

## 6. 다음 단계

Backend 검증 완료 후 순서는 다음과 같다.

1. `backend/Dockerfile`로 버전 태그 이미지 빌드
2. Docker Hub에 버전 태그와 `latest` push
3. EC2에 `compose.release.yml`, `.env` 배치
4. EC2에서 release Compose 실행 및 `/health/live` 확인
5. PostgreSQL과 스키마 등록을 별도 단계로 연결한 뒤 `/health/ready` 확인
6. 마지막으로 Frontend Compose를 별도 배포

이미지 빌드·push와 AWS 명령은 [README.md](README.md)에 정리되어 있다.
