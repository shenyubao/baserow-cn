from django.urls import re_path

from .views import (
    AvailableSkillsView,
    UserSkillConfigListView,
    UserSkillConfigUpdateView,
)

app_name = "baserow_enterprise.api.admin.skills"

urlpatterns = [
    re_path(r"^configs/$", UserSkillConfigListView.as_view(), name="configs"),
    re_path(
        r"^configs/(?P<user_id>[0-9]+)/$",
        UserSkillConfigUpdateView.as_view(),
        name="config_detail",
    ),
    re_path(r"^available/$", AvailableSkillsView.as_view(), name="available"),
]
