from fastapi import APIRouter, HTTPException

from app.services.domain_pack_loader import DomainPack, list_domain_packs, load_domain_pack


router = APIRouter(prefix="/pods", tags=["pods"])


@router.get("")
def get_pods() -> list[dict[str, str]]:
    return [
        {
            "pod": pack.pod,
            "display_name": pack.display_name,
            "description": pack.description,
        }
        for pack in list_domain_packs()
    ]


@router.get("/{pod_name}")
def get_pod(pod_name: str) -> DomainPack:
    try:
        return load_domain_pack(pod_name)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

