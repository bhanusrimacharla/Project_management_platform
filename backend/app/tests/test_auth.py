
# app/tests/test_auth.py

def register_user(client):
    return client.post(
        "/api/auth/register",
        json={
            "full_name": "Test User",
            "email": "test@example.com",
            "password": "TestPass@123"
        }
    )


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_user_registration(client):
    response = register_user(client)

    assert response.status_code == 201
    assert response.json()["full_name"] == "Test User"
    assert response.json()["email"] == "test@example.com"
    assert "hashed_password" not in response.json()


def test_duplicate_email_registration(client):
    register_user(client)

    response = register_user(client)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email is already registered."


def test_login_success(client):
    register_user(client)

    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "TestPass@123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_email_is_case_insensitive(client):
    register_user(client)

    response = client.post(
        "/api/auth/login",
        json={
            "email": "TEST@EXAMPLE.COM",
            "password": "TestPass@123",
        },
    )

    assert response.status_code == 200


def test_login_invalid_password(client):
    register_user(client)

    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "WrongPass@123"
        }
    )

    assert response.status_code == 401


def test_profile_without_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code in (401, 403)


def test_profile_with_token(client):
    register_user(client)

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "TestPass@123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


def test_logout_revokes_token(client):
    register_user(client)

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "TestPass@123"
        }
    )

    token = login_response.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    logout_response = client.post(
        "/api/auth/logout",
        headers=headers
    )

    assert logout_response.status_code == 200

    # The same token must no longer access protected endpoints
    profile_response = client.get(
        "/api/auth/me",
        headers=headers
    )

    assert profile_response.status_code == 401
