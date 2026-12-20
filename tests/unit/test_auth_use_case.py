import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import jwt
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from lib.apps.dependencies import auth_dependencies
from lib.apps.applications.use_cases.auth_use_case import CreateAdmin, LoginAdmin
from lib.apps.domain.entities.admin import Admin


class AuthUseCaseTests(unittest.IsolatedAsyncioTestCase):
    async def test_create_admin_hashes_submitted_password(self):
        repository = SimpleNamespace(
            get_by_email=AsyncMock(return_value=None),
            create_admin=AsyncMock(side_effect=lambda admin: admin),
        )
        data = SimpleNamespace(
            name="New Admin",
            email="new@example.com",
            password="chosen-password",
        )

        with patch(
            "lib.apps.applications.use_cases.auth_use_case.hash_password",
            return_value="hashed-password",
        ) as hash_password:
            admin = await CreateAdmin(repository).execute(data)

        hash_password.assert_called_once_with("chosen-password")
        repository.create_admin.assert_awaited_once()
        self.assertEqual(admin.password_hash, "hashed-password")

    async def test_login_returns_an_access_token(self):
        admin = Admin(
            id="admin-id",
            name="Admin",
            email="admin@example.com",
            password_hash="hashed-password",
            role="admin",
            is_active=True,
            created_at=datetime.now(timezone.utc),
        )
        repository = SimpleNamespace(
            get_by_email=AsyncMock(return_value=admin),
            save_refresh_session=AsyncMock(),
        )
        expires_at = datetime.now(timezone.utc)

        with (
            patch(
                "lib.apps.applications.use_cases.auth_use_case.verify_password",
                return_value=True,
            ),
            patch(
                "lib.apps.applications.use_cases.auth_use_case.create_access_token",
                return_value="access-token",
            ),
            patch(
                "lib.apps.applications.use_cases.auth_use_case.create_refresh_token",
                return_value=("refresh-token", expires_at),
            ),
            patch(
                "lib.apps.applications.use_cases.auth_use_case.hash_refresh_token",
                return_value="refresh-hash",
            ),
        ):
            result = await LoginAdmin(repository).execute(
                "admin@example.com", "password"
            )

        self.assertEqual(result["access_token"], "access-token")
        self.assertEqual(result["refresh_token"], "refresh-token")
        repository.save_refresh_session.assert_awaited_once()


class AuthDependencyTests(unittest.TestCase):
    def test_auth_repository_receives_database(self):
        admins = object()
        sessions = object()
        database = {
            "admins": admins,
            "admin_refresh_sessions": sessions,
        }

        repository = auth_dependencies.get_auth_repository(database)

        self.assertIs(repository.admins, admins)
        self.assertIs(repository.session, sessions)


class RequireAdminTests(unittest.IsolatedAsyncioTestCase):
    async def test_invalid_token_is_logged_without_exposing_token(self):
        token = "sensitive-token"
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=token,
        )
        use_case = SimpleNamespace(execute=AsyncMock())

        with patch(
            "lib.apps.dependencies.auth_dependencies.decode_token",
            side_effect=jwt.InvalidSignatureError,
        ):
            with self.assertLogs(
                "lib.apps.dependencies.auth_dependencies",
                level="WARNING",
            ) as captured_logs:
                with self.assertRaises(HTTPException) as error:
                    await auth_dependencies.require_admin(
                        credentials=credentials,
                        use_case=use_case,
                    )

        self.assertEqual(error.exception.status_code, 401)
        self.assertIn("InvalidSignatureError", captured_logs.output[0])
        self.assertNotIn(token, captured_logs.output[0])


if __name__ == "__main__":
    unittest.main()
