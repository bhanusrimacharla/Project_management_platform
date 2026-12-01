
def can_update_task(user, task) -> bool:
    # Task creator or assigned user can update it.
    return (
        task.creator_id == user.id
        or task.assignee_id == user.id
    )


def can_delete_task(user, task) -> bool:
    # Only the project owner can delete a task,
    # and only while its status is Todo.
    return (
        task.status == "Todo"
        and task.project.owner_id == user.id
    )


def can_complete_task(task) -> bool:
    # A task needs an assignee and required information
    # before it can be marked as Completed.
    return (
        task.assignee_id is not None
        and bool(task.title and task.title.strip())
        and bool(task.description and task.description.strip())
    )
