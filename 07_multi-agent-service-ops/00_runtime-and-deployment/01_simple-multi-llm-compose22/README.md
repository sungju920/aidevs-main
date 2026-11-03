# Simple Multi-LLM - 독립 Compose 배포

Frontend와 Backend를 서로 다른 Compose 프로젝트로 운영한다. 현재 완료 범위는 Backend다.

```text
backend/compose.yml
  |-- backend   FastAPI (:8000)
  `-- redis     Redis 7 (host loopback :6379)

frontend/compose.yml
  `-- frontend  Streamlit (별도 프로젝트)
```

Backend 컨테이너는 Compose 내부 DNS 이름 `redis:6379`로 Redis에 접속한다. Redis는
외부에 공개하지 않고 host에서 점검할 때만 `127.0.0.1:6379`를 사용한다. PostgreSQL과
스키마 등록은 다음 단계이며 이 Compose 프로젝트에 포함하지 않는다.

## Backend 로컬 개발

```bash
cd backend
cp .env.example .env
```

필요한 LLM API 키만 입력한다. DB를 아직 연결하지 않을 때는 예시 `DATABASE_URL`을 그대로
둘 수 있다. 그 다음 Backend와 Redis를 실행한다.

```bash
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

정상 상태를 확인한다.

```bash
curl http://127.0.0.1:8000/health/live
curl http://127.0.0.1:8000/health
```

로그와 종료 명령:

```bash
docker compose logs -f backend
docker compose down
```

`docker compose down`은 Redis volume을 유지한다. 데이터를 실제로 초기화하려는 경우가
아니면 `docker compose down -v`를 사용하지 않는다.

## Backend 이미지 빌드 및 Docker Hub 업로드

아래 `<docker-hub-id>`와 버전은 실제 값으로 바꾼다. 배포 추적을 위해 `latest`만 쓰지
말고 불변 버전 태그를 함께 올린다.

### 같은 CPU 아키텍처에서 일반 빌드

```bash
cd backend
docker login
docker build -t <docker-hub-id>/simple-multi-llm-backend:1.0.0 .
docker tag <docker-hub-id>/simple-multi-llm-backend:1.0.0 \
  <docker-hub-id>/simple-multi-llm-backend:latest
docker push <docker-hub-id>/simple-multi-llm-backend:1.0.0
docker push <docker-hub-id>/simple-multi-llm-backend:latest
```

### Windows/Apple Silicon에서 x86_64 EC2용 빌드

```bash
cd backend
docker login
docker buildx build --platform linux/amd64 \
  -t <docker-hub-id>/simple-multi-llm-backend:1.0.0 \
  -t <docker-hub-id>/simple-multi-llm-backend:latest \
  --push .
```

## AWS Backend EC2 배포

EC2에는 다음 두 파일이 필요하다.

```text
backend/compose.release.yml
backend/.env
```

`.env`의 핵심 예시:

```ini
BACKEND_IMAGE=<docker-hub-id>/simple-multi-llm-backend:1.0.0
BACKEND_PORT=8000
REDIS_PORT=6379

OLLAMA_ENABLED=false
OPENAI_API_KEY=<openai-api-key>
```

EC2에서 배포한다.

```bash
cd ~/simple-multi-llm/backend
chmod 600 .env
docker login
docker compose -f compose.release.yml config --quiet
docker compose -f compose.release.yml pull
docker compose -f compose.release.yml up -d
docker compose -f compose.release.yml ps
curl http://127.0.0.1:8000/health/live
```

DB를 나중에 연결한 뒤에는 `.env`의 `DATABASE_URL`을 실제 주소로 바꾸고
`/health/ready`에서 Redis, DB 연결, 스키마를 함께 검증한다.

## AWS 네트워크 기준

- Backend EC2 `8000`: Frontend EC2 Security Group 또는 ALB에서만 허용
- SSH `22`: 관리자 IP에서만 허용
- Redis `6379`: Security Group에 인바운드 규칙을 만들지 않음
- `.env`, API 키, DB 비밀번호: Git에 커밋하지 않음

## Backend 재배포

`.env`의 `BACKEND_IMAGE`를 새 버전으로 변경한 뒤 실행한다.

```bash
docker compose -f compose.release.yml pull backend
docker compose -f compose.release.yml up -d backend
docker compose -f compose.release.yml ps
curl http://127.0.0.1:8000/health/live
```

이 과정은 Redis volume을 삭제하지 않는다.
