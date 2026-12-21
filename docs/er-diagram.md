# TeamFlow – ER Diagram (Phase 1)

How to read the lines: `||` = exactly one, `|o` = zero or one, `o{` = zero or many.
The table on the "many" side holds the foreign key. Full column rules are in `schema.md`.

```mermaid
erDiagram
    users ||--o{ memberships : "belongs to orgs via"
    organisations ||--o{ memberships : "has members via"
    organisations ||--o{ projects : "owns"
    users ||--o{ projects : "creates"
    projects ||--o{ tasks : "contains"
    users ||--o{ tasks : "creates"
    users |o--o{ tasks : "is assigned"
    tasks ||--o{ comments : "has"
    users ||--o{ comments : "writes"
    tasks ||--o{ activity_log : "has history"
    users ||--o{ activity_log : "performs"
    activity_log ||--o{ notifications : "triggers"
    users ||--o{ notifications : "receives"
    tasks ||--o{ notifications : "is about"

    users {
        bigint id PK
        text email UK
        text password_hash
        text full_name
        timestamptz created_at
    }
    organisations {
        bigint id PK
        text name
        timestamptz created_at
    }
    memberships {
        bigint user_id PK, FK
        bigint org_id PK, FK
        text role "owner | admin | member"
        timestamptz created_at
    }
    projects {
        bigint id PK
        bigint org_id FK
        bigint created_by_id FK
        text name "unique per org"
        timestamptz archived_at "NULL = active"
        timestamptz deleted_at "NULL = not deleted"
    }
    tasks {
        bigint id PK
        bigint project_id FK
        bigint created_by_id FK
        bigint assignee_id FK "NULL = unassigned"
        text title
        text status "todo | in_progress | done"
        text priority "low | medium | high | urgent"
        date due_date "optional"
        timestamptz deleted_at
    }
    comments {
        bigint id PK
        bigint task_id FK
        bigint author_id FK
        text body
        timestamptz created_at
    }
    activity_log {
        bigint id PK
        bigint task_id FK
        bigint actor_id FK
        text action
        text old_value
        text new_value
        timestamptz created_at
    }
    notifications {
        bigint id PK
        bigint user_id FK
        bigint task_id FK
        bigint activity_id FK "unique with user_id"
        text type "task_assigned"
        timestamptz read_at "NULL = unread"
    }
```
