from django.contrib.auth import get_user_model

from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from baserow.api.admin.views import APIListingView

from baserow_enterprise.assistant.models import UserSkillConfig

from .serializers import (
    AvailableSkillSerializer,
    UserSkillConfigSerializer,
    UserSkillConfigUpdateSerializer,
)

User = get_user_model()


class UserSkillConfigListView(APIView):
    """List every user's skill allow/deny configuration.

    Returns one entry per user. Users without an existing UserSkillConfig row
    are returned with empty allowlist/denylist so the admin UI can show and
    edit every user, not just those who already have a config row.
    """

    permission_classes = (IsAdminUser,)
    serializer_class = UserSkillConfigSerializer

    def get(self, request):
        from rest_framework.exceptions import ValidationError

        try:
            page = max(int(request.query_params.get("page", "1")), 1)
        except ValueError:
            raise ValidationError({"page": "Invalid page number."})
        try:
            page_size = max(
                min(int(request.query_params.get("page_size", "100")), 200), 1
            )
        except ValueError:
            raise ValidationError({"page_size": "Invalid page_size."})
        search = (request.query_params.get("search") or "").strip()

        user_qs = User.objects.all().order_by("id")
        if search:
            user_qs = user_qs.filter(
                Q(username__icontains=search) | Q(email__icontains=search)
            )
        total = user_qs.count()
        start = (page - 1) * page_size
        page_users = list(user_qs[start : start + page_size])

        existing = {
            cfg.user_id: cfg
            for cfg in UserSkillConfig.objects.filter(
                user_id__in=[u.id for u in page_users]
            ).select_related("user")
        }
        results = []
        for user in page_users:
            cfg = existing.get(user.id)
            if cfg is None:
                # Build an unsaved instance; the row is created on first update.
                cfg = UserSkillConfig(user=user, allowlist=[], denylist=[])
            results.append(UserSkillConfigSerializer(cfg).data)

        return Response(
            {
                "count": total,
                "next": None,
                "previous": None,
                "results": results,
            }
        )


class UserSkillConfigUpdateView(APIView):
    """Get or update the skill configuration for a single user."""

    permission_classes = (IsAdminUser,)

    @extend_schema(responses=UserSkillConfigSerializer)
    def get(self, request, user_id: int):
        config, _ = UserSkillConfig.objects.get_or_create(
            user_id=user_id, defaults={}
        )
        return Response(UserSkillConfigSerializer(config).data)

    @extend_schema(
        request=UserSkillConfigUpdateSerializer,
        responses=UserSkillConfigSerializer,
    )
    def post(self, request, user_id: int):
        serializer = UserSkillConfigUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        config, _ = UserSkillConfig.objects.get_or_create(
            user_id=user_id, defaults={}
        )
        config.allowlist = serializer.validated_data["allowlist"]
        config.denylist = serializer.validated_data["denylist"]
        config.save()

        return Response(UserSkillConfigSerializer(config).data)


class AvailableSkillsView(APIView):
    """List skills discoverable on the server (from ``BASEROW_SKILLS_DIR``)."""

    permission_classes = (IsAdminUser,)

    @extend_schema(responses=AvailableSkillSerializer(many=True))
    def get(self, request):
        from baserow_enterprise.assistant.skills import discover_all_skills

        skills = discover_all_skills()
        data = [
            {"name": name, "description": getattr(skill, "description", "") or ""}
            for name, skill in sorted(skills.items())
        ]
        return Response(data)
