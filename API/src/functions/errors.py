from ..imports import JSONResponse, Request, requests, status


HTTP_STATUS_LABELS: dict[int, str] = {
    100: "Continue",
    101: "Switching Protocols",
    102: "Processing",
    200: "OK",
    201: "Created",
    202: "Accepted",
    204: "No Content",
    301: "Moved Permanently",
    302: "Found",
    303: "See Other",
    304: "Not Modified",
    307: "Temporary Redirect",
    308: "Permanent Redirect",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    408: "Request Timeout",
    409: "Conflict",
    410: "Gone",
    429: "Too Many Requests",
    500: "Internal Server Error",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
}


GNS3_ERRORS: dict[int, str] = {
    status.HTTP_404_NOT_FOUND: "La ressource est introuvable dans GNS3.",
    status.HTTP_409_CONFLICT: "L’état actuel de GNS3 bloque cette opération.",
    status.HTTP_429_TOO_MANY_REQUESTS: "GNS3 limite temporairement les appels.",
    status.HTTP_503_SERVICE_UNAVAILABLE: "GNS3 est temporairement indisponible.",
}


def handle_gns3_error(
    _request: Request,
    exc: requests.RequestException,
) -> JSONResponse:
    if isinstance(exc, requests.Timeout):
        return JSONResponse(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            content={"detail": "GNS3 a mis trop de temps à répondre."},
        )

    upstream_response = exc.response

    if upstream_response is not None:
        code = upstream_response.status_code
        if code in GNS3_ERRORS:
            retry_after = upstream_response.headers.get("Retry-After")
            headers = {"Retry-After": retry_after} if retry_after is not None and code in (429, 503) else None
            return JSONResponse(
                status_code=code,
                content={"detail": GNS3_ERRORS[code]},
                headers=headers,
            )

    return JSONResponse(
        status_code=status.HTTP_502_BAD_GATEWAY,
        content={"detail": "La communication avec GNS3 a échoué."},
    )


def handle_unexpected_error(
    _request: Request,
    _exc: Exception,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Une erreur interne est survenue."},
    )
