from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from patients.models import Patient

from .models import PatientDoctorMapping
from .serializers import AssignedDoctorSerializer, MappingSerializer


class MappingListCreateView(APIView):
    """POST /api/mappings/  and  GET /api/mappings/"""

    @extend_schema(tags=["Mappings"], summary="List all patient-doctor mappings", responses=MappingSerializer(many=True))
    def get(self, request):
        # select_related joins patient/doctor in one SQL query (faster).
        mappings = PatientDoctorMapping.objects.filter(
            patient__created_by=request.user
        ).select_related("patient", "doctor")
        return Response(MappingSerializer(mappings, many=True).data)

    @extend_schema(tags=["Mappings"], summary="Assign a doctor to a patient", request=MappingSerializer, responses={201: MappingSerializer})
    def post(self, request):
        # context lets the serializer see request.user
        serializer = MappingSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class MappingDetailView(APIView):
    """
    GET    /api/mappings/<patient_id>/ -> doctors assigned to that patient
    DELETE /api/mappings/<id>/         -> remove that mapping
    (Same URL shape; the HTTP method decides what the number means.)
    """

    @extend_schema(
        tags=["Mappings"],
        operation_id="mappings_doctors_of_patient",
        summary="Get all doctors assigned to a patient",
        description="The number in the URL is the **patient id**.",
        parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH, description="Patient id (NOT a mapping id)")],
        responses=AssignedDoctorSerializer(many=True),
    )
    def get(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk, created_by=request.user)
        mappings = patient.mappings.select_related("doctor")
        return Response(AssignedDoctorSerializer(mappings, many=True).data)

    @extend_schema(
        tags=["Mappings"],
        operation_id="mappings_delete",
        summary="Remove a doctor from a patient",
        description="The number in the URL is the **mapping id** returned when the doctor was assigned.",
        parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH, description="Mapping id (NOT a patient id)")],
        responses={204: None},
    )
    def delete(self, request, pk):
        mapping = get_object_or_404(
            PatientDoctorMapping, pk=pk, patient__created_by=request.user
        )
        mapping.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
