# Ekstraktor

Ekstraktor zadań z notatek ze spotkania — API, które przyjmuje surowy tekst notatki i zwraca listę zadań do wykonania w formacie JSON.

> **Status: w budowie.** Endpoint działa i jest pokryty testem, ale logika ekstrakcji jest na razie zaślepką (zwraca stałą listę zadań). Integracja z modelem LLM przez OpenRouter jest kolejnym krokiem.

## Opis

Wrzucasz notatkę ze spotkania jako zwykły tekst, dostajesz z powrotem ustrukturyzowaną listę zadań wraz z ich liczbą. Docelowo listę wyciąga model językowy; obecnie zwracane są dane przykładowe, żeby ustabilizować kontrakt API.

## Stos technologiczny

- Python 3.12
- [FastAPI](https://fastapi.tiangolo.com/) — warstwa HTTP
- [Pydantic](https://docs.pydantic.dev/) — walidacja danych wejściowych i wyjściowych
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) — konfiguracja z `.env`
- [uv](https://docs.astral.sh/uv/) — zarządzanie zależnościami
- pytest — testy

## Instalacja

```bash
git clone <adres-repozytorium>
cd ekstraktor
uv sync
```

## Konfiguracja

Utwórz plik `.env` w katalogu głównym projektu:

```env
OPENROUTER_API_KEY=twoj_klucz_api
```

Plik `.env` jest w `.gitignore` — nigdy nie trafia do repozytorium.

| Zmienna | Wymagana | Opis |
| --- | --- | --- |
| `OPENROUTER_API_KEY` | tak | Klucz API do [OpenRouter](https://openrouter.ai/). Aplikacja nie wystartuje bez niego. |

## Uruchomienie

```bash
uv run fastapi dev main.py
```

Aplikacja wystartuje na `http://127.0.0.1:8000`. Interaktywna dokumentacja jest dostępna pod `http://127.0.0.1:8000/docs`.

## API

### `POST /ekstrakcja`

Przyjmuje tekst notatki, zwraca listę wyekstrahowanych zadań.

**Żądanie**

```json
{
  "tekst": "Na spotkaniu ustaliliśmy, że trzeba wysłać maila do HR i poprawić webhooka."
}
```

| Pole | Typ | Wymagane | Opis |
| --- | --- | --- | --- |
| `tekst` | `string` | tak | Treść notatki ze spotkania |

**Odpowiedź `200 OK`**

```json
{
  "zadania": [
    "wysłać maila do HR",
    "poprawic webhook w n8n",
    "zadzwonic do klienta 10.08"
  ],
  "liczba_zadan": 3
}
```

| Pole | Typ | Opis |
| --- | --- | --- |
| `zadania` | `string[]` | Lista zadań wyciągniętych z notatki |
| `liczba_zadan` | `int` | Liczba elementów w `zadania` |

**Odpowiedź `422 Unprocessable Entity`** — gdy brakuje pola `tekst` lub ma zły typ (obsługiwane automatycznie przez Pydantic).

**Przykład wywołania**

```bash
curl -X POST http://127.0.0.1:8000/ekstrakcja \
  -H "Content-Type: application/json" \
  -d '{"tekst": "notatka ze spotkania"}'
```

## Testy

```bash
uv run pytest
```

## Struktura projektu

```
ekstraktor/
├── main.py           # aplikacja FastAPI, modele i endpoint /ekstrakcja
├── config.py         # ustawienia wczytywane z .env
├── test_main.py      # testy endpointu
├── pyproject.toml    # zależności projektu
└── .env              # sekrety (poza repozytorium)
```

## Plan rozwoju

- [ ] Podpięcie modelu LLM przez OpenRouter zamiast zaślepki
- [ ] Obsługa błędów API modelu (timeouty, limity, nieprawidłowa odpowiedź)
- [ ] Walidacja długości i pustego tekstu wejściowego
- [ ] Rozszerzenie struktury zadania o termin i osobę odpowiedzialną
- [ ] Testy dla przypadków brzegowych i błędów

## Licencja

Do ustalenia.
