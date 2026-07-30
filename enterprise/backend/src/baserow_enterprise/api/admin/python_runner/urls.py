from django.urls import path

from .views import (
    PythonContainerRegistryAdminView,
    PythonRuntimeImageAdminView,
    VerifyPythonRuntimeImageView,
)

app_name = "baserow_enterprise.api.admin.python_runner"

urlpatterns = [
    path("registries/", PythonContainerRegistryAdminView.as_view(), name="registries"),
    path("registries/<int:object_id>/", PythonContainerRegistryAdminView.as_view(), name="registry"),
    path("images/", PythonRuntimeImageAdminView.as_view(), name="images"),
    path("images/<int:object_id>/", PythonRuntimeImageAdminView.as_view(), name="image"),
    path("images/<int:object_id>/verify/", VerifyPythonRuntimeImageView.as_view(), name="verify"),
]
