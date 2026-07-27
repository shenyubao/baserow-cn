"""
Dev-only authentication backend that lets users log in with either their
`username` or `email`. The default Django backend only matches
`USERNAME_FIELD` (= `username` for `auth.User`), but Baserow's login form
sends `email`, so without this nobody can authenticate against the default
`auth.User` model in a pure-dev setup.

Used only by `dev.py` (BASEROW_USE_DEV_AUTH_BACKEND=True). Has no effect in
test/prod/e2e settings.
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import AllowAllUsersModelBackend
from django.db.models import Q


class EmailOrUsernameModelBackend(AllowAllUsersModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        UserModel = get_user_model()
        try:
            user = UserModel._default_manager.get(
                Q(**{UserModel.USERNAME_FIELD: username}) | Q(email__iexact=username)
            )
        except UserModel.DoesNotExist:
            # Run the default password hasher anyway to avoid timing attacks.
            UserModel().set_password(password)
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
