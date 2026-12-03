
def register_user(client, full_name, email):
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": full_name,
            "email": email,
            "password": "Password@123",
        },
    )
    assert response.status_code == 201
    return response.json()


def login_user(client, email):
    response = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": "Password@123",
        },
    )
    assert response.status_code == 200

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_project(client, headers, name, status="Active"):
    response = client.post(
        "/api/projects",
        headers=headers,
        json={
            "name": name,
            "description": f"{name} description",
            "status": status,
        },
    )
    assert response.status_code == 201
    return response.json()


def create_task(client, headers, project_id, title, assignee_id=None):
    response = client.post(
        f"/api/projects/{project_id}/tasks",
        headers=headers,
        json={
            "title": title,
            "description": f"{title} description",
            "priority": "Medium",
            "assignee_id": assignee_id,
        },
    )
    assert response.status_code == 201
    return response.json()


def get_dashboard(client, headers):
    return client.get(
        "/api/dashboard/summary",
        headers=headers,
    )


def test_dashboard_requires_authentication(client):
    response = client.get("/api/dashboard/summary")

    assert response.status_code == 401


def test_new_user_dashboard_is_empty(client):
    register_user(client, "User One", "user1@example.com")
    headers = login_user(client, "user1@example.com")

    response = get_dashboard(client, headers)

    assert response.status_code == 200
    assert response.json() == {
        "total_projects": 0,
        "active_projects": 0,
        "total_tasks": 0,
        "completed_tasks": 0,
        "pending_tasks": 0,
    }


def test_dashboard_counts_projects_and_tasks(client):
    register_user(client, "Owner", "owner@example.com")
    member = register_user(client, "Member", "member@example.com")

    owner_headers = login_user(client, "owner@example.com")

    # Create two projects with different statuses
    project1 = create_project(
        client, owner_headers, "Project One", "Active"
    )
    create_project(
        client, owner_headers, "Project Two", "Completed"
    )

    # Add a member so tasks can be assigned
    client.post(
        f"/api/projects/{project1['id']}/members",
        headers=owner_headers,
        json={"user_id": member["id"]},
    )

    # Create three tasks
    task1 = create_task(
        client, owner_headers, project1["id"], "Task One", member["id"]
    )
    create_task(
        client, owner_headers, project1["id"], "Task Two"
    )
    create_task(
        client, owner_headers, project1["id"], "Task Three"
    )

    # Complete one task
    update_response = client.put(
        f"/api/tasks/{task1['id']}",
        headers=owner_headers,
        json={"status": "Completed"},
    )
    assert update_response.status_code == 200

    response = get_dashboard(client, owner_headers)

    assert response.status_code == 200
    assert response.json() == {
        "total_projects": 2,
        "active_projects": 1,
        "total_tasks": 3,
        "completed_tasks": 1,
        "pending_tasks": 2,
    }


def test_dashboard_includes_shared_projects_only(client):
    register_user(client, "Owner", "owner@example.com")
    member = register_user(client, "Member", "member@example.com")
    register_user(client, "Outsider", "outsider@example.com")

    owner_headers = login_user(client, "owner@example.com")
    member_headers = login_user(client, "member@example.com")
    outsider_headers = login_user(client, "outsider@example.com")

    # Owner creates a project and shares it with the member
    project = create_project(
        client, owner_headers, "Shared Project"
    )

    add_member_response = client.post(
        f"/api/projects/{project['id']}/members",
        headers=owner_headers,
        json={"user_id": member["id"]},
    )
    assert add_member_response.status_code == 201

    create_task(
        client, owner_headers, project["id"], "Shared Task"
    )

    # Outsider creates a separate project
    outsider_project = create_project(
        client, outsider_headers, "Private Project"
    )
    create_task(
        client,
        outsider_headers,
        outsider_project["id"],
        "Private Task",
    )

    # Owner sees their own project
    owner_response = get_dashboard(client, owner_headers)
    assert owner_response.json()["total_projects"] == 1
    assert owner_response.json()["total_tasks"] == 1

    # Member sees the shared project
    member_response = get_dashboard(client, member_headers)
    assert member_response.json()["total_projects"] == 1
    assert member_response.json()["total_tasks"] == 1

    # Outsider sees only their own project
    outsider_response = get_dashboard(client, outsider_headers)
    assert outsider_response.json()["total_projects"] == 1
    assert outsider_response.json()["total_tasks"] == 1
