"""Custom pagination classes for HireTrack API."""

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class StandardPagination(PageNumberPagination):
    """
    Standard paginator — returns page metadata alongside results.

    Response shape::

        {
            "count": 42,
            "next": "http://.../api/v1/applications/?page=3",
            "previous": "http://.../api/v1/applications/?page=1",
            "total_pages": 3,
            "current_page": 2,
            "results": [...]
        }
    """

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response(
            {
                "count": self.page.paginator.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "total_pages": self.page.paginator.num_pages,
                "current_page": self.page.number,
                "results": data,
            }
        )

    def get_paginated_response_schema(self, schema):
        return {
            "type": "object",
            "properties": {
                "count":        {"type": "integer", "example": 42},
                "next":         {"type": "string",  "nullable": True, "format": "uri"},
                "previous":     {"type": "string",  "nullable": True, "format": "uri"},
                "total_pages":  {"type": "integer", "example": 3},
                "current_page": {"type": "integer", "example": 1},
                "results":      schema,
            },
        }
