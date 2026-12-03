
# app/tests/test_projects.py

def create_user(client, full_name, email):
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": full_name,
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
    return {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }


def create_project(client, headers, name="Test Project"):
    return client.post(
        "/api/projects",
        headers=headers,
        json={
            "name": name,
            "description": "Project created for automated testing"
        }
    )


def setup_two_users(client):
    owner = create_user(
        client, "Project Owner", "owner@example.com"
    )
    member = create_user(
        client, "Project Member", "member@example.com"
    )

    owner_headers = login_user(client, "owner@example.com")
    member_headers = login_user(client, "member@example.com")

    return owner, member, owner_headers, member_headers


def test_create_project(client):
    _, _, owner_headers, _ = setup_two_users(client)

    response = create_project(client, owner_headers)

    assert response.status_code == 201
    assert response.json()["name"] == "Test Project"
    assert response.json()["status"] == "Active"


def test_list_user_projects(client):
    _, _, owner_headers, _ = setup_two_users(client)

    create_project(client, owner_headers)

    response = client.get(
        "/api/projects",
        headers=owner_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_member_can_view_project(client):
    _, member, owner_headers, member_headers = setup_two_users(client)

    project_response = create_project(client, owner_headers)
    project_id = project_response.json()["id"]

    add_response = client.post(
        f"/api/projects/{project_id}/members",
        headers=owner_headers,
        json={"user_id": member["id"]}
    )

    assert add_response.status_code == 201

    response = client.get(
        f"/api/projects/{project_id}",
        headers=member_headers
    )

    assert response.status_code == 200


def test_member_cannot_update_project(client):
    _, member, owner_headers, member_headers = setup_two_users(client)

    project_response = create_project(client, owner_headers)
    project_id = project_response.json()["id"]

    client.post(
        f"/api/projects/{project_id}/members",
        headers=owner_headers,
        json={"user_id": member["id"]}
    )

    response = client.put(
        f"/api/projects/{project_id}",
        headers=member_headers,
        json={"name": "Unauthorized Update"}
    )

    assert response.status_code == 403


def test_owner_can_update_project(client):
    _, _, owner_headers, _ = setup_two_users(client)

    project_response = create_project(client, owner_headers)
    project_id = project_response.json()["id"]

    response = client.put(
        f"/api/projects/{project_id}",
        headers=owner_headers,
        json={"name": "Updated Project"}
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Project"


def test_duplicate_project_member_rejected(client):
    _, member, owner_headers, _ = setup_two_users(client)

    project_response = create_project(client, owner_headers)
    project_id = project_response.json()["id"]

    endpoint = f"/api/projects/{project_id}/members"

    first_response = client.post(
        endpoint,
        headers=owner_headers,
        json={"user_id": member["id"]}
    )

    second_response = client.post(
        endpoint,
        headers=owner_headers,
        json={"user_id": member["id"]}
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_project_member_can_be_added_by_email_and_listed_by_name(client):
    owner, member, owner_headers, _ = setup_two_users(client)
    project = create_project(client, owner_headers).json()

    add_response = client.post(
        f"/api/projects/{project['id']}/members",
        headers=owner_headers,
        json={"email": member["email"].upper()},
    )
    assert add_response.status_code == 201

    response = client.get(
        f"/api/projects/{project['id']}/members",
        headers=owner_headers,
    )
    assert response.status_code == 200
    participants = response.json()
    assert {item["full_name"] for item in participants} == {
        owner["full_name"], member["full_name"]
    }
    assert {item["role"] for item in participants} == {"owner", "member"}


def test_member_cannot_delete_project(client):
    _, member, owner_headers, member_headers = setup_two_users(client)

    project_response = create_project(client, owner_headers)
    project_id = project_response.json()["id"]

    client.post(
        f"/api/projects/{project_id}/members",
        headers=owner_headers,
        json={"user_id": member["id"]}
    )

    response = client.delete(
        f"/api/projects/{project_id}",
        headers=member_headers
    )

    assert response.status_code == 403


def test_owner_can_delete_project(client):
    _, _, owner_headers, _ = setup_two_users(client)

    project_response = create_project(client, owner_headers)
    project_id = project_response.json()["id"]

    response = client.delete(
        f"/api/projects/{project_id}",
        headers=owner_headers
    )

    assert response.status_code == 200

    get_response = client.get(
        f"/api/projects/{project_id}",
        headers=owner_headers
    )

    assert get_response.status_code == 404
