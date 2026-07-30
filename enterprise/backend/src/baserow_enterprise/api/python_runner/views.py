from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from baserow.core.models import Workspace
from baserow_enterprise.python_runner.models import PythonRuntimeImage

from .serializers import SelectablePythonRuntimeImageSerializer


class SelectablePythonRuntimeImagesView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        workspace_id = request.query_params.get("workspace_id")
        if (
            not workspace_id
            or not Workspace.objects.filter(
                pk=workspace_id, workspaceuser__user=request.user
            ).exists()
        ):
            return Response({"detail": "Workspace not found."}, status=404)
        images = PythonRuntimeImage.objects.filter(
            verification_status=PythonRuntimeImage.VerificationStatus.VERIFIED,
            is_selectable=True,
            is_hidden=False,
            is_emergency_blocked=False,
        )
        serializer = SelectablePythonRuntimeImageSerializer(images, many=True)
        return Response(serializer.data)
