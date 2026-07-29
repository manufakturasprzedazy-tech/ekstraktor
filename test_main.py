from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

async def fake_wolaj_model(tekst: str) -> str:
    return '{"zadania": ["Najlepsze AI na świecie", "Wdrożyć RAG"], "liczba_zadan": 2}'

async def fake_wywolaj_zly_JSON(tekst: str) -> str:
    return '["zadania": {"Wdrożyć RAG"}]'

def test_ekstrakcja_zwraca_liste_zadan(monkeypatch):
    monkeypatch.setattr("main.wolaj_model", fake_wolaj_model)
    odpowiedz = client.post("/ekstrakcja", json={"tekst": "notatka z spotkania"})
    assert odpowiedz.status_code == 200
    dane = odpowiedz.json()
    assert dane["liczba_zadan"] == 2
    assert dane["liczba_zadan"] == len(dane["zadania"])
    assert "Najlepsze AI na świecie" in dane["zadania"]

def test_zly_json_zwraca_502(monkeypatch):
    monkeypatch.setattr("main.wolaj_model", fake_wywolaj_zly_JSON)
    odpowiedz = client.post("/ekstrakcja", json={"tekst": "blebleble"})
    assert odpowiedz.status_code == 502