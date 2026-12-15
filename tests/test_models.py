from models import User


def test_user_password_hashing_behaves_correctly():
    """Test password hashing and password verification."""

    # Arrange: Create a test user and define a password
    user = User(username="test_user")
    password = "TestPassword123!"

    # Act: Hash and store the password
    user.set_password(password)

    # Assert: Verify that the password is not stored in plain text
    assert user.password_hash != password

    # Assert: Verify that the correct password is accepted
    assert user.check_password(password) is True

    # Assert: Verify that an incorrect password is rejected
    assert user.check_password("WrongPassword") is False


