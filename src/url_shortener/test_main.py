from fastapi.testclient import TestClient

from url_shortener.main import app

client = TestClient(app)


def test_health():
    respuesta = client.get("/health")            # 1. haces la petición
    assert respuesta.status_code == 200          # 2. revisas el código HTTP
    assert respuesta.json() == {"status": "ok"}  # 3. revisas el contenido

def test_shorten():
    response = client.post("/shorten", json={
        "url": "https://overthewire.org/wargames/bandit/bandit6.html"
        })
    assert response.status_code == 200

    assert "code" in response.json()

def test_get_url():
    url = "https://www.google.com/search?q=hacer+hashes+con+python+para+url+shortener&sca_esv=b25fc54cabd32cef&rlz=1C5AJCO_enMX1200MX1200&biw=1462&bih=724&sxsrf=AKL5yDj6Rb5pvBv9PRglHMi68Rt8sPqEKA%3A1798061032548&ei=6Dssa6L_IM-wqtsPn7O8uQc&oq=hacer+hashes+con+python+para+url+shor&gs_lp=Egxnd3Mtd2l6LXNlcnAiJWhhY2VyIGhhc2hlcyBjb24gcHl0aG9uIHBhcmEgdXJsIHNob3IqBwgAGAoYoAEyBxAhGAoYoAEyBxAhGAoYoAFIoCdQowNY9B9wA3gBkAEAmAGrAaAB9AuqAQQxMS41uAEDyAEA-AEBmAIToALPDMICChAAGEcY1gQYsAPCAgUQIRifBcICBRAhGKABwgIEECEYFZgDAIgGAZAGApIHBDE0LjWgB9pAsgcEMTEuNbgHxQzCBwYwLjE4LjHIByWACAE&sclient=gws-wiz-serp"
    short_url = client.post("/shorten", json={
        "url": url
    }).json()

    response = client.get(f"/{short_url['code']}", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == url

def test_nonexistent_code():
    response = client.get("/noexiste")
    assert response.status_code == 404