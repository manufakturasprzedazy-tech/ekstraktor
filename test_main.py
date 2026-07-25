from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_ekstrakcja_zwraca_liste_zadan():
    odpowiedz = client.post("/ekstrakcja", json={"tekst": "notatka z spotkania"})
    assert odpowiedz.status_code == 200
    dane = odpowiedz.json()
    assert dane["liczba_zadan"] == 3
    assert dane["liczba_zadan"] == len(dane["zadania"])
    assert "poprawic webhook w n8n" in dane["zadania"]