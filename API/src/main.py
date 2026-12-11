from .imports import FastAPI, requests
from .routes.routers import router
from .functions.errors import handle_gns3_error, handle_unexpected_error

app = FastAPI(
    title="Lab on Demand",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)
app.add_exception_handler(requests.RequestException, handle_gns3_error)
app.add_exception_handler(Exception, handle_unexpected_error)

app.include_router(router)
