
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Project, ProjectMember, User
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.authorization.policy_engine import authorize


def create_project(db: Session, data: ProjectCreate, user: User):
    project = Project(
        name=data.name,
        description=data.description,
        status=data.status,
        owner_id=user.id,
    )

    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def get_user_projects(db: Session, user: User):
    return (
        db.query(Project)
        .outerjoin(
            ProjectMember,
            ProjectMember.project_id == Project.id,
        )
        .filter(
            (Project.owner_id == user.id)
            | (ProjectMember.user_id == user.id)
        )
        .distinct()
        .order_by(Project.created_at.desc())
        .all()
    )


def get_project(db: Session, project_id: int, user: User):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found.",
        )

    authorize(user, "view_project", project)
    return project


def update_project(
    db: Session,
    project_id: int,
    data: ProjectUpdate,
    user: User,
):
    project = get_project(db, project_id, user)
    authorize(user, "update_project", project)

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(project, field, value)

    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project_id: int, user: User):
    project = get_project(db, project_id, user)
    authorize(user, "delete_project", project)

    db.delete(project)
    db.commit()

    return {"message": "Project deleted successfully."}


def add_project_member(
    db: Session,
    project_id: int,
    member_id: int,
    user: User,
):
    project = get_project(db, project_id, user)
    authorize(user, "add_project_member", project)

    member = db.query(User).filter(User.id == member_id).first()

    if not member or not member.is_active:
        raise HTTPException(
            status_code=404,
            detail="Active user not found.",
        )

    if member.id == project.owner_id:
        raise HTTPException(
            status_code=400,
            detail="The project owner is already a project member.",
        )

    existing = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == member_id,
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="User is already a project member.",
        )

    membership = ProjectMember(
        project_id=project_id,
        user_id=member_id,
    )

    db.add(membership)
    db.commit()
    db.refresh(membership)
    return membership


def remove_project_member(
    db: Session,
    project_id: int,
    member_id: int,
    user: User,
):
    project = get_project(db, project_id, user)
    authorize(user, "remove_project_member", project)

    membership = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == member_id,
    ).first()

    if not membership:
        raise HTTPException(
            status_code=404,
            detail="Project member not found.",
        )

    db.delete(membership)
    db.commit()

    return {"message": "Project member removed successfully."}
