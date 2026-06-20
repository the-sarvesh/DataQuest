from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


DOMAIN_PACK_DIR = Path(__file__).resolve().parents[1] / "domain_packs"


class DomainPack(BaseModel):
    pod: str
    display_name: str
    description: str
    default_time_zone: str = "Asia/Kolkata"
    tables: list[dict[str, Any]] = Field(default_factory=list)
    metrics: list[dict[str, Any]] = Field(default_factory=list)
    guardrails: list[str] = Field(default_factory=list)
    golden_queries: list[dict[str, Any]] = Field(default_factory=list)


def load_domain_pack(pod: str) -> DomainPack:
    path = DOMAIN_PACK_DIR / f"{pod}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Domain pack not found: {pod}")
    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}
    return DomainPack.model_validate(data)


def list_domain_packs() -> list[DomainPack]:
    return [load_domain_pack(path.stem) for path in sorted(DOMAIN_PACK_DIR.glob("*.yaml"))]

