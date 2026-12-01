
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Project, ProjectMember, Task, User
from app.schemas.task import TaskCreate, TaskUpdate
from app.authorization.policy_engine import authorize
from math import ceil

VALID_PRIORITIES = {"Low", "Medium", "High"}
VALID_STATUSES = {"Todo", "In Progress", "Completed"}


def get_project_or_404(db: Session, project_id: int) -> Project:
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    return project


def ensure_project_member(
    db: Session,
    project: Project,
    user_id: int,
):
    if project.owner_id == user_id:
        return

    membership = db.query(ProjectMember).filter(
        ProjectMember.project_id == project.id,
        ProjectMember.user_id == user_id,
    ).first()

    if not membership:
        raise HTTPException(
            status_code=400,
            detail="Assignee must be a member of this project.",
        )


def validate_priority(priority: str):
    if priority not in VALID_PRIORITIES:
        raise HTTPException(
            status_code=422,
            detail="Priority must be Low, Medium, or High.",
        )


def validate_status(status_value: str):
    if status_value not in VALID_STATUSES:
        raise HTTPException(
            status_code=422,
            detail="Status must be Todo, In Progress, or Completed.",
        )


def create_task(
    db: Session,
    project_id: int,
    data: TaskCreate,
    user: User,
):
    project = get_project_or_404(db, project_id)
    authorize(user, "create_task", project)

    validate_priority(data.priority)

    if data.assignee_id is not None:
        assignee = db.query(User).filter(
            User.id == data.assignee_id,
            User.is_active == True,
        ).first()

        if not assignee:
            raise HTTPException(status_code=404, detail="Assignee not found.")

        ensure_project_member(db, project, assignee.id)

    task = Task(
        title=data.title,
        description=data.description,
        priority=data.priority,
        status="Todo",
        project_id=project.id,
        creator_id=user.id,
        assignee_id=data.assignee_id,
        due_date=data.due_date,
    )

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task_or_404(db: Session, task_id: int) -> Task:
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    return task



def get_project_tasks(
    db: Session,
    project_id: int,
    user: User,
    search: str | None = None,
    status_filter: str | None = None,
    priority_filter: str | None = None,
    page: int = 1,
    page_size: int = 10,
):
    project = get_project_or_404(db, project_id)
    authorize(user, "view_project", project)

    query = db.query(Task).filter(Task.project_id == project_id)

    # Search by task title or description.
    if search:
        query = query.filter(
            (Task.title.ilike(f"%{search}%"))
            | (Task.description.ilike(f"%{search}%"))
        )

    # Filter by task status.
    if status_filter:
        validate_status(status_filter)
        query = query.filter(Task.status == status_filter)

    # Filter by task priority.
    if priority_filter:
        validate_priority(priority_filter)
        query = query.filter(Task.priority == priority_filter)

    total = query.count()

    tasks = (
        query.order_by(Task.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "items": tasks,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": ceil(total / page_size) if total else 0,
    }


def get_task(
    db: Session,
    task_id: int,
    user: User,
):
    task = get_task_or_404(db, task_id)
    authorize(user, "view_project", task.project)
    return task


def update_task(
    db: Session,
    task_id: int,
    data: TaskUpdate,
    user: User,
):
    task = get_task(db, task_id, user)
    authorize(user, "update_task", task)

    changes = data.model_dump(exclude_unset=True)

    if "priority" in changes and changes["priority"] is not None:
        validate_priority(changes["priority"])

    if "status" in changes and changes["status"] is not None:
        validate_status(changes["status"])

        if changes["status"] == "Completed":
            authorize(user, "complete_task", task)

    if "assignee_id" in changes and changes["assignee_id"] is not None:
        assignee = db.query(User).filter(
            User.id == changes["assignee_id"],
            User.is_active == True,
        ).first()

        if not assignee:
            raise HTTPException(status_code=404, detail="Assignee not found.")

        ensure_project_member(db, task.project, assignee.id)

    for field, value in changes.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


def delete_task(
    db: Session,
    task_id: int,
    user: User,
):
    task = get_task(db, task_id, user)
    authorize(user, "delete_task", task)

    db.delete(task)
    db.commit()

    return {"message": "Task deleted successfully."}
