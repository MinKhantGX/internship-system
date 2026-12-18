from django.shortcuts import render

from rest_framework import generics
from .models import InternshipRequest
from .serializers import InternshipRequestSerializer

# GET list of requests & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        queryset = InternshipRequest.objects.all()
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status__iexact=status_param)
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer
