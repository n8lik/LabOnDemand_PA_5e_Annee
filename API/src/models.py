from .imports import BaseModel, Field


class CreateVmInput(BaseModel):
    name: str = Field(min_length=1)
    template_id: str = Field(min_length=1)
    x: int = 0
    y: int = 0


class LinkEndpoint(BaseModel):
    node_id: str = Field(min_length=1)
    adapter_number: int = Field(ge=0)
    port_number: int = Field(ge=0)


class CreateLinkInput(BaseModel):
    source: LinkEndpoint
    destination: LinkEndpoint
