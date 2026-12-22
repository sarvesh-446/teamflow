# TeamFlow – API Endpoints (Phase 1)

## Conventions

- URLs are nouns, methods are verbs. Plural resource names.
- Shallow nesting: create/list inside the parent (`/projects/{id}/tasks`),
  single items by their own id (`/tasks/{id}`).
- Filters, sorting and pagination are query parameters.
- All endpoints except signup, login and health need a valid access token (JWT).
- "member" = any member of the organisation that owns the resource.

## Status codes – how to choose

1. Not logged in / token invalid or expired → **401**
2. Body or query parameters fail validation → **422**
3. Doesn't exist, or belongs to an org I'm not in → **404** (don't reveal it exists)
4. Logged in and can see it, but my role can't do this → **403**
5. Valid request that clashes with current state (duplicate, archived, last owner) → **409**

Success: **200** (read/update), **201** (created, body = new item), **204** (deleted, no body).
**500** is never returned on purpose – it means a bug.

## Pagination (all list endpoints)

- Query parameters: `limit` (default 20, max 100) and `offset` (rows to skip, default 0).
- Always a stable order with `id` as tie-breaker (e.g. `ORDER BY created_at DESC, id DESC`).
- Response shape:
    ```json
    {"items": [...], "total": 312, "limit": 20, "offset": 40}
    ```
- Later upgrade: keyset (cursor) pagination for deep pages.

---

## Auth & users

| Method | Path           | Who       | Success                    | Errors                     |
| ------ | -------------- | --------- | -------------------------- | -------------------------- |
| POST   | `/auth/signup` | anyone    | 201 user                   | 409 email taken, 422       |
| POST   | `/auth/login`  | anyone    | 200 access token           | 401 wrong credentials, 422 |
| GET    | `/users/me`    | logged in | 200 me + my orgs and roles | 401                        |

## Organisations & members

| Method | Path                               | Who         | Success                      | Errors                                   |
| ------ | ---------------------------------- | ----------- | ---------------------------- | ---------------------------------------- |
| POST   | `/orgs`                            | logged in   | 201 org (I become owner)     | 401, 422                                 |
| GET    | `/orgs/{org_id}`                   | member      | 200 org                      | 401, 404                                 |
| GET    | `/orgs/{org_id}/members`           | member      | 200 paginated list           | 401, 404                                 |
| POST   | `/orgs/{org_id}/members`           | owner/admin | 201 membership               | 401, 403, 404, 409 already a member, 422 |
| PATCH  | `/orgs/{org_id}/members/{user_id}` | owner       | 200 membership (role change) | 401, 403, 404, 409 last owner, 422       |
| DELETE | `/orgs/{org_id}/members/{user_id}` | owner       | 204                          | 401, 403, 404, 409 last owner            |

## Projects

| Method | Path                      | Who         | Success                                     | Errors                             |
| ------ | ------------------------- | ----------- | ------------------------------------------- | ---------------------------------- |
| POST   | `/orgs/{org_id}/projects` | owner/admin | 201 project                                 | 401, 403, 404, 409 name taken, 422 |
| GET    | `/orgs/{org_id}/projects` | member      | 200 paginated list                          | 401, 404                           |
| GET    | `/projects/{project_id}`  | member      | 200 project                                 | 401, 404                           |
| PATCH  | `/projects/{project_id}`  | owner/admin | 200 project (rename / `{"archived": true}`) | 401, 403, 404, 409 name taken, 422 |
| DELETE | `/projects/{project_id}`  | owner/admin | 204 (soft delete)                           | 401, 403, 404                      |

## Tasks

| Method | Path                                                                         | Who                            | Success                                    | Errors                                                          |
| ------ | ---------------------------------------------------------------------------- | ------------------------------ | ------------------------------------------ | --------------------------------------------------------------- |
| POST   | `/projects/{project_id}/tasks`                                               | member                         | 201 task                                   | 401, 404, 409 project archived, 422 (incl. assignee not in org) |
| GET    | `/projects/{project_id}/tasks?status=&assignee_id=&priority=&limit=&offset=` | member                         | 200 paginated list                         | 401, 404, 422 bad filter                                        |
| GET    | `/tasks/{task_id}`                                                           | member                         | 200 task                                   | 401, 404                                                        |
| PATCH  | `/tasks/{task_id}`                                                           | creator, assignee, owner/admin | 200 task                                   | 401, 403, 404, 409 project archived, 422                        |
| DELETE | `/tasks/{task_id}`                                                           | creator, owner/admin           | 204 (soft delete)                          | 401, 403, 404                                                   |
| GET    | `/users/me/tasks?status=&limit=&offset=`                                     | logged in                      | 200 paginated list of tasks assigned to me | 401, 422                                                        |

## Comments

| Method | Path                        | Who    | Success                           | Errors                              |
| ------ | --------------------------- | ------ | --------------------------------- | ----------------------------------- |
| POST   | `/tasks/{task_id}/comments` | member | 201 comment                       | 401, 404, 409 project archived, 422 |
| GET    | `/tasks/{task_id}/comments` | member | 200 paginated list (oldest first) | 401, 404                            |
| PATCH  | `/comments/{comment_id}`    | author | 200 comment                       | 401, 403, 404, 422                  |
| DELETE | `/comments/{comment_id}`    | author | 204                               | 401, 403, 404                       |

## Activity

| Method | Path                        | Who    | Success                           | Errors   |
| ------ | --------------------------- | ------ | --------------------------------- | -------- |
| GET    | `/tasks/{task_id}/activity` | member | 200 paginated list (newest first) | 401, 404 |

Activity entries are written by the system only – there is no POST/PATCH/DELETE.

## Notifications

| Method | Path                                                 | Who       | Success                             | Errors                   |
| ------ | ---------------------------------------------------- | --------- | ----------------------------------- | ------------------------ |
| GET    | `/users/me/notifications?unread=true&limit=&offset=` | logged in | 200 paginated list                  | 401, 422                 |
| PATCH  | `/notifications/{notification_id}`                   | recipient | 200 (`{"read": true}` sets read_at) | 401, 404 (not mine), 422 |
| POST   | `/users/me/notifications/read-all`                   | logged in | 204                                 | 401                      |

Notifications are created by the background worker only – there is no POST for clients.

## Health

| Method | Path      | Who    | Success                | Errors |
| ------ | --------- | ------ | ---------------------- | ------ |
| GET    | `/health` | anyone | 200 `{"status": "ok"}` | –      |
