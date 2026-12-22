# TeamFlow – Architecture (Phase 1)

## Components

```
Client (Swagger now, frontend later)
      │ HTTP + JWT
      ▼
FastAPI app (Uvicorn) ──SQL──▶ PostgreSQL ◀──SQL── ARQ worker
      │                                             ▲
      └──────── enqueue job ──▶ Redis ── job ───────┘
```

| Part        | Its one job                                                                          |
| ----------- | ------------------------------------------------------------------------------------ |
| FastAPI app | Receive HTTP requests, validate, apply business rules, respond                       |
| PostgreSQL  | Permanent storage – the source of truth for all tables                               |
| Redis       | Shared job queue between the app and the worker (later also caching / rate limiting) |
| ARQ worker  | Separate process that runs background jobs, with retries                             |

All four run together locally with Docker Compose.

## Layers inside the app

| Layer        | Job                                                  | Examples                                                  |
| ------------ | ---------------------------------------------------- | --------------------------------------------------------- |
| routers/     | HTTP only: path/query/body, auth token, status codes | 401 bad token, 422 bad body (Pydantic)                    |
| services/    | Business rules and transactions                      | 404 not my org, 403 wrong role, 409 archived / last owner |
| db/ (models) | Talking to PostgreSQL                                | SQLAlchemy models and queries                             |

Routers call services; services call the database. Services never deal with HTTP details.

## Core rule

**Do the main change inside the request (in a transaction); send side effects to the worker.**

- Main change = what the user asked for → saved before responding, so the response is true.
- Side effect = what follows from it (notifications) → background job, retried on failure.
- Enqueue jobs only **after** the transaction commits, so a job never refers to a change that was rolled back.

## Flow 1 – Meera creates a task

`POST /projects/2/tasks {"title": "Fix login"}`

1. Router: token check (401), Pydantic body validation (422).
2. Service: load project 2; missing or not in Meera's org → 404.
3. Service: project archived → 409.
4. Service, one transaction: insert `tasks` row + insert `activity_log` (`task_created`). Commit.
5. Router: 201 with the new task.
   No worker involved – no notification for task creation.

## Flow 2 – Ravi assigns task 5 to Meera

`PATCH /tasks/5 {"assignee_id": 4}`

1. Router: token check (401), Pydantic body validation (422).
2. Service: load task 5; missing or not in Ravi's org → 404.
3. Service: Ravi must be creator, assignee or admin/owner → else 403.
4. Service: Meera must be a member of the same org → else 422; project archived → 409.
5. Service, one transaction: update `tasks.assignee_id`, insert `activity_log`
   (`assignee_changed`, old → new) = activity #42. Commit.
6. Service: enqueue job in Redis: "notify for activity #42".
7. Router: 200 with the updated task.
8. Worker: picks up the job, inserts `notifications (user_id = Meera, activity_id = 42)`.
9. Worker crash + retry: the second insert is blocked by `UNIQUE (user_id, activity_id)` → no duplicate.
10. Meera calls `GET /users/me/notifications` and sees it.

## Known edge cases (handled in Phase 1)

- Last owner: demoting/removing the only owner → 409. Two owners stepping down at once is a
  race condition → count + update in one transaction with `SELECT ... FOR UPDATE`.
- Enqueue fails after commit (Redis down): the task is saved but no job exists.
  Phase 1: log the error. Later fix: "outbox" pattern (write the job to a Postgres table in the
  same transaction; a poller moves it to Redis).
