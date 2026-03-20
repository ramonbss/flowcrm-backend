from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Standardizes error responses across the entire API.
    Returns: { "status": "error", "code": HTTP_CODE, "details": { ... } }
    """
    # Call DRF's default exception handler first to get the standard error response.
    response = exception_handler(exc, context)

    if response is not None:
        # Standardize the data structure for error responses
        response.data = {
            "status": "error",
            "code": response.status_code,
            "details": response.data,
        }
        return response

    # If response is None, it's an unhandled exception (usually 500)
    return Response(
        {
            "status": "error",
            "code": 500,
            "details": "An unexpected server error occurred.",
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
