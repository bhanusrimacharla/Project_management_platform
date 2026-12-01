
from fastapi import HTTPException, status

from app.models import Project, Task
from app.authorization.project_policies import (
    can_view_project,
    can_update_project,
    can_delete_project,
    can_create_task,
    can_add_project_member,
    can_remove_project_member,
)
from app.authorization.task_policies import (
    can_update_task,
    can_delete_task,
    can_complete_task,
)


def authorize(user, action: str, resource) -> bool:
    """
    Central PBAC function.
    Allows or denies an action based on the user,
    requested action, and resource.
    """

    allowed = False

    if isinstance(resource, Project):
        if action == "view_project":
            allowed = can_view_project(user, resource)

        elif action == "update_project":
            allowed = can_update_project(user, resource)

        elif action == "delete_project":
            allowed = can_delete_project(user, resource)

        elif action == "create_task":
            allowed = can_create_task(user, resource)

        elif action == "add_project_member":
            allowed = can_add_project_member(user,resource)

        elif action == "remove_project_member":
            allowed = can_remove_project_member(user, resource)

    elif isinstance(resource, Task):
        if action == "update_task":
            allowed = can_update_task(user, resource)

        elif action == "delete_task":
            allowed = can_delete_task(user, resource)

        elif action == "complete_task":
            allowed = (
                can_update_task(user, resource)
                and can_complete_task(resource)
            )

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action.",
        )

    return True
