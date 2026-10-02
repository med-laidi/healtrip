import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from conversations.models import Conversation

User = get_user_model()


@pytest.fixture
def user():
    return User.objects.create_user(
        username="testuser",
        password="testpassword123",
    )


@pytest.fixture
def client():
    return APIClient()


@pytest.mark.django_db
def test_chat_requires_authentication(client):
    response = client.post(
        "/post-chate/",
        {"message": "I have a headache"},
        format="json",
    )

    assert response.status_code == 401


@pytest.mark.django_db
def test_chat_requires_message(client, user):
    client.force_authenticate(user=user)

    response = client.post(
        "/post-chate/",
        {"message": ""},
        format="json",
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_user_cannot_access_other_user_conversation(client):
    user_a = User.objects.create_user(
        username="user_a",
        password="password123",
    )

    user_b = User.objects.create_user(
        username="user_b",
        password="password123",
    )

    conversation = Conversation.objects.create(
        sender=user_a,
    )

    client.force_authenticate(user=user_b)

    response = client.post(
        "/post-chate/",
        {
            "conversation": conversation.id,
            "message": "Hello",
        },
        format="json",
    )

    assert response.status_code in [403, 404]