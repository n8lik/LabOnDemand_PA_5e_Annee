from ..functions.vms import (
    create_vm_from_template,
    list_templates,
    list_vms,
    delete_vm,
    link_ports,
    unlink_ports,
    set_vm_power,
)
from ..imports import APIRouter, status
from ..models import CreateLinkInput, CreateVmInput

router = APIRouter()


@router.get("/hello")
def hello_world():
    return {"message": "Hello World"}


@router.post("/vms/create", status_code=status.HTTP_200_OK)
def create_vm(payload: CreateVmInput) -> dict:
    return create_vm_from_template(**payload.model_dump())


@router.get("/vms/list_templates", status_code=status.HTTP_201_CREATED)
def get_vm_templates() -> list[dict[str, str]]:
    return list_templates()


@router.get("/vms/list", status_code=status.HTTP_200_OK)
def get_vms() -> list[dict]:
    return list_vms()


@router.delete("/vms/delete/{node_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vm_endpoint(node_id: str) -> None:
    delete_vm(node_id)


@router.post("/vms/link", status_code=201)
def create_link(payload: CreateLinkInput) -> dict:
    return link_ports(**payload.model_dump())


@router.delete("/vms/unlink/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_link(link_id: str) -> None:
    unlink_ports(link_id)


@router.post("/vms/start/{node_id}", status_code=status.HTTP_204_NO_CONTENT)
def start_vm(node_id: str) -> None:
    set_vm_power(node_id, start=True)


@router.post("/vms/stop/{node_id}", status_code=status.HTTP_204_NO_CONTENT)
def stop_vm(node_id: str) -> None:
    set_vm_power(node_id, start=False)
