# API Design

Initial backend endpoints:

- `GET /health`
- `GET /pods`
- `GET /pods/{pod_name}`
- `POST /ask`
- `POST /metric-review`
- `POST /feedback`
- `GET /admin/feedback`
- `POST /admin/feedback/{id}/approve`
- `POST /admin/feedback/{id}/reject`
- `POST /evaluation/run`
- `GET /evaluation/results`
- `GET /traces/{session_id}`

The first implemented endpoint is `/health`.

