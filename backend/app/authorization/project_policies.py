
def is_project_member(user, project) -> bool:
    # The project owner can also access their project.
    if project.owner_id == user.id:
        return True

    return any(
        member.user_id == user.id
        for member in project.members
    )


def can_view_project(user, project) -> bool:
    # Only project members and its owner can view it.
    return is_project_member(user, project)


def can_update_project(user, project) -> bool:
    # Only the project owner can update it.
    return project.owner_id == user.id


def can_delete_project(user, project) -> bool:
    # Only the project owner can delete it.
    return project.owner_id == user.id


def can_create_task(user, project) -> bool:
    # Only project members and its owner can create tasks.
    return is_project_member(user, project)


def can_add_project_member(user, project) -> bool:
    return project.owner_id == user.id


def can_remove_project_member(user, project) -> bool:
    return project.owner_id == user.id
