import pytest


@pytest.mark.smoke
def test_reports_healthy(client):
    response = client.health.check()

    assert response.status_code == 200
    assert response.body.status == "healthy"
    assert response.body.timestamp
