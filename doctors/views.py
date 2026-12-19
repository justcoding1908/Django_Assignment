from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Doctor
from .serializers import DoctorSerializer


class DoctorListCreateView(APIView):
    """POST /api/doctors/  and  GET /api/doctors/"""

    @extend_schema(tags=["Doctors"], summary="List doctor", responses=DoctorSerializer(many=True))
    def get(self, request):
        # Doctors are shared: every logged-in user sees all of them.
        return Response(DoctorSerializer(Doctor.objects.all(), many=True).data)

    @extend_schema(tags=["Doctors"], summary="Add a doctor", request=DoctorSerializer, responses={201: DoctorSerializer})
    def post(self, request):
        serializer = DoctorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(created_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class DoctorDetailView(APIView):
    """GET / PUT / DELETE  /api/doctors/<id>/"""

    @extend_schema(tags=["Doctors"], summary="Get one doctor", responses=DoctorSerializer)
    def get(self, request, pk):
        doctor = get_object_or_404(Doctor, pk=pk)
        return Response(DoctorSerializer(doctor).data)

    @extend_schema(tags=["Doctors"], summary="Update a doctor", request=DoctorSerializer, responses=DoctorSerializer)
    def put(self, request, pk):
        doctor = self._get_owned_doctor(request, pk)
        serializer = DoctorSerializer(doctor, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(tags=["Doctors"], summary="Delete a doctor", responses={204: None})
    def delete(self, request, pk):
        self._get_owned_doctor(request, pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    def _get_owned_doctor(self, request, pk):
        # Anyone can read a doctor, but only the creator may change/delete it.
        doctor = get_object_or_404(Doctor, pk=pk)
        if doctor.created_by_id != request.user.id:
            raise PermissionDenied("You can only modify doctors you created.")
        return doctor
