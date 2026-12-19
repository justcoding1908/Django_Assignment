from django.conf import settings
from django.db import models


class Patient(models.Model):
    # ForeignKey = "many patients belong to one user". on_delete=CASCADE means
    # if the user is deleted, their patients are deleted too.
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="patients",  # lets us write user.patients.all()
    )
    name = models.CharField(max_length=150)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10)
    address = models.TextField(blank=True)
    medical_history = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)  # set once on creation
    updated_at = models.DateTimeField(auto_now=True)      # refreshed on every save

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name
