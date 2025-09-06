
import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# 1) Asegura que la app leerá esta DB antes de importar app/modelos
os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"

# 2) Importa Base y MODELOS antes de crear el schema (para que se registren las tablas)
from src.db import Base, get_db
from src import models  # noqa: F401  <-- registra tablas en Base.metadata

# 3) Crea un engine que COMPARTA la misma memoria entre conexiones
engine = create_engine(
    os.environ["DATABASE_URL"],
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,        # <- clave para una sola BD en memoria
)

TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# 4) Importa la app DESPUÉS de setear todo lo anterior
from src.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _create_schema():
    # Crea todas las tablas una vez para la sesión de tests
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# 5) Sobrescribe el dependency de DB para que la app use nuestra sesión de tests
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    return TestClient(app)
