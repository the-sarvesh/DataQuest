from collections.abc import Generator
from typing import Any
from urllib.parse import quote_plus

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings, get_settings


def build_oracle_engine(settings: Settings | None = None) -> Engine:
    """Build a SQLAlchemy engine for Oracle Autonomous Database.

    We use python-oracledb Thin mode so the hackathon setup does not require
    Oracle Instant Client. Wallet and TNS files stay local under `.secrets/`.
    """

    settings = settings or get_settings()
    if not settings.oracle_configured:
        raise RuntimeError("Oracle is not configured. Create .env from .env.example first.")

    assert settings.oracle_user is not None
    assert settings.oracle_password is not None
    assert settings.oracle_dsn is not None
    assert settings.oracle_config_dir is not None
    assert settings.oracle_wallet_location is not None

    password = quote_plus(settings.oracle_password.get_secret_value())
    url = f"oracle+oracledb://{settings.oracle_user}:{password}@{settings.oracle_dsn}"

    connect_args: dict[str, str] = {
        "config_dir": str(settings.oracle_config_dir),
        "wallet_location": str(settings.oracle_wallet_location),
    }
    if settings.oracle_wallet_password:
        connect_args["wallet_password"] = settings.oracle_wallet_password.get_secret_value()

    return create_engine(url, connect_args=connect_args, pool_pre_ping=True)


def raw_oracle_connect(settings: Settings | None = None) -> Any:
    """Create a direct python-oracledb connection for connectivity checks."""

    import oracledb

    settings = settings or get_settings()
    if not settings.oracle_configured:
        raise RuntimeError("Oracle is not configured. Create .env from .env.example first.")

    assert settings.oracle_user is not None
    assert settings.oracle_password is not None
    assert settings.oracle_dsn is not None
    assert settings.oracle_config_dir is not None
    assert settings.oracle_wallet_location is not None

    kwargs: dict[str, str] = {
        "user": settings.oracle_user,
        "password": settings.oracle_password.get_secret_value(),
        "dsn": settings.oracle_dsn,
        "config_dir": str(settings.oracle_config_dir),
        "wallet_location": str(settings.oracle_wallet_location),
    }
    if settings.oracle_wallet_password:
        kwargs["wallet_password"] = settings.oracle_wallet_password.get_secret_value()
    return oracledb.connect(**kwargs)


SessionLocal = sessionmaker(autocommit=False, autoflush=False)


def get_session() -> Generator[Session, None, None]:
    engine = build_oracle_engine()
    SessionLocal.configure(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def ping_oracle(settings: Settings | None = None) -> dict[str, str | bool]:
    """Return a safe Oracle connectivity status without exposing credentials."""

    settings = settings or get_settings()
    if not settings.oracle_configured:
        return {"configured": False, "connected": False, "message": "Oracle env vars are not configured."}

    try:
        engine = build_oracle_engine(settings)
        with engine.connect() as connection:
            value = connection.execute(text("SELECT 1 FROM dual")).scalar_one()
        return {"configured": True, "connected": value == 1, "message": "Oracle connection succeeded."}
    except Exception as exc:  # noqa: BLE001 - health endpoint should report safe diagnostics.
        return {"configured": True, "connected": False, "message": exc.__class__.__name__}
