from django.urls import path

from .views import SelectablePythonRuntimeImagesView

app_name = "baserow_enterprise.api.python_runner"

urlpatterns = [
    path(
        "python-runtime-images/",
        SelectablePythonRuntimeImagesView.as_view(),
        name="images",
    ),
]
