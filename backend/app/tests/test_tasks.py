
# app/tests/test_tasks.py

def create_user(client, name, email):
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": "TestPass@123"
        }
    )
    assert response.status_code == 201
    return response.json()


def login_user(client, email):
    response = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": "TestPass@123"
        }
    )
    assert response.status_code == 200

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def setup_task_environment(client):
    owner = create_user(client, "Project Owner", "owner@example.com")
    assignee = create_user(client, "Task Assignee", "assignee@example.com")
    outsider = create_user(client, "Other Member", "other@example.com")

    owner_headers = login_user(client, "owner@example.com")
    assignee_headers = login_user(client, "assignee@example.com")
    outsider_headers = login_user(client, "other@example.com")

    project_response = client.post(
        "/api/projects",
        headers=owner_headers,
        json={
            "name": "Task Testing Project",
            "description": "Project for task API tests"
        }
    )
    assert project_response.status_code == 201

    project_id = project_response.json()["id"]

    # Add both users as project members.
    for user in [assignee, outsider]:
        response = client.post(
            f"/api/projects/{project_id}/members",
            headers=owner_headers,
            json={"user_id": user["id"]}
        )
        assert response.status_code == 201

    return {
        "project_id": project_id,
        "owner_headers": owner_headers,
        "assignee_headers": assignee_headers,
        "outsider_headers": outsider_headers,
        "assignee_id": assignee["id"]
    }


def create_task(client, env, title="Test Task", assignee_id=None):
    return client.post(
        f"/api/projects/{env['project_id']}/tasks",
        headers=env["owner_headers"],
        json={
            "title": title,
            "description": "Task created for automated testing",
            "priority": "Medium",
            "assignee_id": assignee_id
        }
    )


def test_create_task(client):
    env = setup_task_environment(client)

    response = create_task(
        client,
        env,
        assignee_id=env["assignee_id"]
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Test Task"
    assert response.json()["status"] == "Todo"
    assert response.json()["priority"] == "Medium"
    assert response.json()["creator"]["full_name"] == "Project Owner"
    assert response.json()["assignee"]["full_name"] == "Task Assignee"


def test_create_task_with_invalid_priority(client):
    env = setup_task_environment(client)

    response = client.post(
        f"/api/projects/{env['project_id']}/tasks",
        headers=env["owner_headers"],
        json={
            "title": "Invalid Priority Task",
            "description": "Testing invalid priority",
            "priority": "Urgent"
        }
    )

    assert response.status_code == 422


def test_get_project_tasks(client):
    env = setup_task_environment(client)
    create_task(client, env, "First Task")
    create_task(client, env, "Second Task")

    response = client.get(
        f"/api/projects/{env['project_id']}/tasks",
        headers=env["owner_headers"]
    )

    assert response.status_code == 200
    assert response.json()["total"] == 2
    assert len(response.json()["items"]) == 2


def test_search_and_filter_tasks(client):
    env = setup_task_environment(client)

    create_task(client, env, "Design Login Page")
    create_task(client, env, "Write Documentation")

    response = client.get(
        f"/api/projects/{env['project_id']}/tasks",
        headers=env["owner_headers"],
        params={
            "search": "Login",
            "priority": "Medium",
            "status": "Todo"
        }
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["title"] == "Design Login Page"


def test_task_pagination(client):
    env = setup_task_environment(client)

    create_task(client, env, "Task One")
    create_task(client, env, "Task Two")
    create_task(client, env, "Task Three")

    response = client.get(
        f"/api/projects/{env['project_id']}/tasks",
        headers=env["owner_headers"],
        params={"page": 1, "page_size": 2}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["total"] == 3
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["page_size"] == 2
    assert data["total_pages"] == 2


def test_get_task_details(client):
    env = setup_task_environment(client)

    task_response = create_task(client, env)
    task_id = task_response.json()["id"]

    response = client.get(
        f"/api/tasks/{task_id}",
        headers=env["owner_headers"]
    )

    assert response.status_code == 200
    assert response.json()["id"] == task_id


def test_task_creator_can_update(client):
    env = setup_task_environment(client)

    task_response = create_task(client, env)
    task_id = task_response.json()["id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers=env["owner_headers"],
        json={"title": "Updated Task"}
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Task"


def test_assignee_can_update_task(client):
    env = setup_task_environment(client)

    task_response = create_task(
        client,
        env,
        assignee_id=env["assignee_id"]
    )
    task_id = task_response.json()["id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers=env["assignee_headers"],
        json={"status": "In Progress"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "In Progress"


def test_unrelated_project_member_cannot_update_task(client):
    env = setup_task_environment(client)

    task_response = create_task(
        client,
        env,
        assignee_id=env["assignee_id"]
    )
    task_id = task_response.json()["id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers=env["outsider_headers"],
        json={"title": "Unauthorized Update"}
    )

    assert response.status_code == 403


def test_task_cannot_be_completed_without_assignee(client):
    env = setup_task_environment(client)

    task_response = create_task(client, env)
    task_id = task_response.json()["id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers=env["owner_headers"],
        json={"status": "Completed"}
    )

    assert response.status_code == 403


def test_assignee_can_complete_task(client):
    env = setup_task_environment(client)

    task_response = create_task(
        client,
        env,
        assignee_id=env["assignee_id"]
    )
    task_id = task_response.json()["id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers=env["assignee_headers"],
        json={"status": "Completed"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Completed"


def test_owner_can_delete_todo_task(client):
    env = setup_task_environment(client)

    task_response = create_task(client, env)
    task_id = task_response.json()["id"]

    response = client.delete(
        f"/api/tasks/{task_id}",
        headers=env["owner_headers"]
    )

    assert response.status_code == 200


def test_assignee_cannot_delete_task(client):
    env = setup_task_environment(client)

    task_response = create_task(
        client,
        env,
        assignee_id=env["assignee_id"]
    )
    task_id = task_response.json()["id"]

    response = client.delete(
        f"/api/tasks/{task_id}",
        headers=env["assignee_headers"]
    )

    assert response.status_code == 403


def test_owner_cannot_delete_non_todo_task(client):
    env = setup_task_environment(client)

    task_response = create_task(client, env)
    task_id = task_response.json()["id"]

    update_response = client.put(
        f"/api/tasks/{task_id}",
        headers=env["owner_headers"],
        json={"status": "In Progress"}
    )
    assert update_response.status_code == 200

    delete_response = client.delete(
        f"/api/tasks/{task_id}",
        headers=env["owner_headers"]
    )

    assert delete_response.status_code == 403
