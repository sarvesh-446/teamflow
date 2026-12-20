# TeamFlow – Requirements (Phase 1)

## Roles (per organisation)
- owner: everything, including managing members and deleting the organisation
- admin: manage projects and members (except owners)
- member: work on tasks and comments

A user can belong to many organisations, with a different role in each.
The role belongs to the membership (user + organisation), not to the user.

## Accounts
R1. As a visitor, I can sign up with email + password.
    Rule: email is unique; passwords are stored hashed (argon2), never in plain text.
R2. As a user, I can log in and receive an access token (JWT).
R3. As a user, I can see my profile and the organisations I belong to.

## Organisations
R4. As a user, I can create an organisation; I become its owner.
R5. As an owner/admin, I can add an existing user to my organisation with a role.
R6. As an owner, I can change a member's role or remove them.
    Rule: an organisation must always have at least one owner.
R7. As a member, I can list the members of my organisation.

## Projects
R8.  As an owner/admin, I can create a project in my organisation.
R9.  As a member, I can list and view my organisation's projects.
R10. As an owner/admin, I can archive a project.
     Rule: tasks in an archived project are read-only.

## Tasks
R11. As a member, I can create a task in a project with:
     title, description, status, priority, due date, assignee.
     - status ∈ {todo, in_progress, done}, default todo
     - priority ∈ {low, medium, high, urgent}, default medium
     - due date is optional
     Rule: the assignee must be a member of the same organisation.
R12. As a member, I can list a project's tasks, filtered by status, assignee
     and priority, sorted and paginated.
R13. A task can be edited by: its creator, its assignee, and admins/owner.
R14. A task can be deleted by: its creator and admins/owner.
     The assignee can change the task's status (including to done) but cannot delete it.

## Comments & activity
R15. As a member, I can comment on a task, and edit/delete my own comments.
R16. The system records an activity entry (who, what, when) for:
     task created, status changed, assignee changed, comment added.
     Rule: the change and its activity entry are saved together, or not at all (one transaction).
R17. As a member, I can view the activity feed of a task.

## Notifications
R18. When a task is assigned to me, I get an in-app notification.
     Rule: created by a background worker, retried on failure, never duplicated.

## Cross-cutting rules
X1. Tenant isolation: a user can never read or change data from an organisation
    they don't belong to.
    - Resource in an organisation I'm not a member of → 404 Not Found
      (don't reveal that it exists).
    - I'm a member, but my role doesn't allow the action → 403 Forbidden.
X2. All list endpoints are paginated.
X3. Every record has created_at / updated_at.
X4. Tasks and projects are soft-deleted (deleted_at is set, the row is kept).
    All queries exclude deleted rows (WHERE deleted_at IS NULL).
    Reason: deletes can be undone, and the activity log keeps valid references.
    Cost: every query must remember the filter.

## Out of scope for Phase 1
Email invitations, file attachments, real-time updates, sub-tasks, sprints.