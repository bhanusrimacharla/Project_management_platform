from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models import Project, ProjectMember, Task, User


def get_dashboard_summary(db: Session, user: User):

    # Get projects owned by the user or shared with them
    accessible_projects = (
        db.query(Project.id)
        .outerjoin(
            ProjectMember,
            ProjectMember.project_id == Project.id,
        )
        .filter(
            or_(
                Project.owner_id == user.id,
                ProjectMember.user_id == user.id,
            )
        )
        .distinct()
        .subquery()
    )

    # Count total projects
    total_projects = (
        db.query(func.count(Project.id))
        .filter(Project.id.in_(accessible_projects))
        .scalar()
        or 0
    )

    # Count active projects
    active_projects = (
        db.query(func.count(Project.id))
        .filter(
            Project.id.in_(accessible_projects),
            Project.status == "Active",
        )
        .scalar()
        or 0
    )

    # Count all tasks in accessible projects
    total_tasks = (
        db.query(func.count(Task.id))
        .filter(Task.project_id.in_(accessible_projects))
        .scalar()
        or 0
    )

    # Count completed tasks
    completed_tasks = (
        db.query(func.count(Task.id))
        .filter(
            Task.project_id.in_(accessible_projects),
            Task.status == "Completed",
        )
        .scalar()
        or 0
    )

    # Pending includes Todo and In Progress
    pending_tasks = total_tasks - completed_tasks

    return {
        "total_projects": total_projects,
        "active_projects": active_projects,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
    }