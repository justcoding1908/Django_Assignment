from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Patient
from .serializers import PatientSerializer


class PatientListCreateView(APIView):
    """POST /api/patients/  and  GET /api/patients/"""

    @extend_schema(tags=["Patients"], summary="List patient", responses=PatientSerializer(many=True))
    def get(self, request):
        # Only the patients created by the logged-in user (request.user).
        patients = Patient.objects.filter(created_by=request.user)
        return Response(PatientSerializer(patients, many=True).data)

    @extend_schema(tags=["Patients"], summary="Add a patient", request=PatientSerializer, responses={201: PatientSerializer})
    def post(self, request):
        serializer = PatientSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(created_by=request.user)  # extra field filled by us, not the client
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PatientDetailView(APIView):
    """GET / PUT / DELETE  /api/patients/<id>/"""

    def get_patient(self, request, pk):
        # Filtering by created_by means other users' patients give 404.
        return get_object_or_404(Patient, pk=pk, created_by=request.user)

    @extend_schema(tags=["Patients"], summary="Get one patient", responses=PatientSerializer)
    def get(self, request, pk):
        return Response(PatientSerializer(self.get_patient(request, pk)).data)

    @extend_schema(tags=["Patients"], summary="Update a patient", request=PatientSerializer, responses=PatientSerializer)
    def put(self, request, pk):
        patient = self.get_patient(request, pk)
        serializer = PatientSerializer(patient, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(tags=["Patients"], summary="Delete a patient", responses={204: None})
    def delete(self, request, pk):
        self.get_patient(request, pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
