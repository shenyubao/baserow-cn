from django.db.models.deletion import ProtectedError
from rest_framework import status
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from baserow_enterprise.python_runner.models import (
    PythonContainerRegistry,
    PythonRuntimeImage,
)
from baserow_enterprise.python_runner.tasks import verify_python_runtime_image

from .serializers import PythonContainerRegistrySerializer, PythonRuntimeImageSerializer


class ModelAdminView(APIView):
    permission_classes = (IsAdminUser,)
    model = None
    serializer_class = None

    def get(self, request, object_id=None):
        value = (
            self.model.objects.all()
            if object_id is None
            else self.model.objects.get(pk=object_id)
        )
        return Response(self.serializer_class(value, many=object_id is None).data)

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def patch(self, request, object_id):
        serializer = self.serializer_class(
            self.model.objects.get(pk=object_id), data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, object_id):
        try:
            self.model.objects.get(pk=object_id).delete()
        except ProtectedError:
            return Response({"detail": "This object is still referenced."}, status=409)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PythonContainerRegistryAdminView(ModelAdminView):
    model = PythonContainerRegistry
    serializer_class = PythonContainerRegistrySerializer


class PythonRuntimeImageAdminView(ModelAdminView):
    model = PythonRuntimeImage
    serializer_class = PythonRuntimeImageSerializer


class VerifyPythonRuntimeImageView(APIView):
    permission_classes = (IsAdminUser,)

    def post(self, request, object_id):
        image = PythonRuntimeImage.objects.get(pk=object_id)
        if image.verification_status == PythonRuntimeImage.VerificationStatus.VERIFIED:
            return Response({"detail": "Verified images are immutable."}, status=409)
        task = verify_python_runtime_image.delay(image.id)
        return Response({"task_id": task.id}, status=status.HTTP_202_ACCEPTED)
