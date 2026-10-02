from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        data = response.data

        if isinstance(data, dict) and "detail" in data:
            response.data = {"detail": str(data["detail"])}
        elif isinstance(data, dict):
            response.data = {
                "detail": "Validation error.",
                "errors": data,
            }
        elif isinstance(data, list):
            response.data = {
                "detail": "Validation error.",
                "errors": data,
            }
        else:
            response.data = {"detail": str(data)}

        return response

    if isinstance(exc, DjangoValidationError):
        return Response(
            {"detail": "Validation error.", "errors": exc.message_dict if hasattr(exc, "message_dict") else exc.messages},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, IntegrityError):
        return Response(
            {"detail": "Database integrity error."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return None