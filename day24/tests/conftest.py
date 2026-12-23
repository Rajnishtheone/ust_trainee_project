from datetime import date
import pytest
from api import create_app
from api.extensions import db
from api.models import Batch


@pytest.fixture
def app():
    app = create_app("config.TestConfig")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_batch(app):
    with app.app_context():
        batch = Batch(name="Batch-Nov-2026-15", started_on=date(2026, 11, 1))
        db.session.add(batch)
        db.session.commit()
        return batch.id
