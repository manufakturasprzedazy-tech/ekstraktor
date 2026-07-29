# Ekstraktor

Ekstraktor zadań z notatek ze spotkania — API, które przyjmuje surowy tekst notatki i zwraca listę zadań do wykonania w formacie JSON.

> **Status: w budowie.** Endpoint jest podłączony do prawdziwego modelu językowego przez OpenRouter i pokryty testami (ścieżka poprawna + błędna odpowiedź modelu). Brakuje jeszcze obsługi błędów sieciowych i walidacji wejścia.

## Opis

Wrzucasz notatkę ze spotkania jako zwykły tekst, dostajesz z powrotem ustrukturyzowaną listę zadań wraz z ich liczbą. Listę wyciąga model językowy wywoływany przez [OpenRouter](https://openrouter.ai/); odpowiedź modelu jest parsowana i walidowana schematem Pydantic, więc API zawsze zwraca albo poprawną strukturę, albo jawny błąd.

## Stos technologiczny

- Python 3.12
- [FastAPI](https://fastapi.tiangolo.com/) — warstwa HTTP
- [Pydantic](https://docs.pydantic.dev/) — walidacja danych wejściowych i wyjściowych
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) — konfiguracja z `.env`
- [OpenAI SDK](https://github.com/openai/openai-python) (`AsyncOpenAI`) — klient HTTP do modelu, wskazany na endpoint OpenRouter
- [OpenRouter](https://openrouter.ai/) — dostawca modelu (`qwen/qwen3.6-flash`)
- [uv](https://docs.astral.sh/uv/) — zarządzanie zależnościami
- pytest — testy

## Jak to działa

1. Endpoint przyjmuje `{"tekst": "..."}` i waliduje go modelem `DaneWejsciowe`.
2. `wolaj_model()` buduje prompt instruujący model, by zwrócił **czysty JSON** (bez bloków ` ``` ` i bez komentarzy) i wysyła go do OpenRouter.
3. Surowa odpowiedź jest parsowana przez `json.loads()`, a następnie walidowana schematem `WynikEkstrakcji`.
4. Jeśli model zwróci coś, co nie jest poprawnym JSON-em albo nie pasuje do schematu, API odpowiada `502` zamiast przepuszczać śmieci dalej.

Model jest na razie wpisany na stałe w `main.py` — wyniesienie go do konfiguracji jest w planie rozwoju.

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
    "poprawić webhooka"
  ],
  "liczba_zadan": 2
}
```

| Pole | Typ | Opis |
| --- | --- | --- |
| `zadania` | `string[]` | Lista zadań wyciągniętych z notatki |
| `liczba_zadan` | `int` | Liczba elementów w `zadania` |

Treść odpowiedzi generuje model, więc dla tego samego wejścia sformułowania zadań mogą się różnić między wywołaniami. Stała jest tylko struktura.

**Odpowiedź `422 Unprocessable Entity`** — gdy brakuje pola `tekst` lub ma zły typ (obsługiwane automatycznie przez Pydantic).

**Odpowiedź `502 Bad Gateway`** — gdy model zwrócił odpowiedź, której nie da się użyć:

```json
{
  "detail": "Błąd struktury JSON"
}
```

| `detail` | Kiedy |
| --- | --- |
| `Błąd struktury JSON` | Odpowiedź modelu nie jest poprawnym JSON-em |
| `Błąd walidacji struktury` | JSON jest poprawny, ale nie pasuje do schematu `WynikEkstrakcji` |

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

Testy **nie wywołują prawdziwego modelu** — `wolaj_model` jest podmieniany przez `monkeypatch`, więc zestaw jest szybki, deterministyczny i nie zużywa kredytów na OpenRouter.

| Test | Co sprawdza |
| --- | --- |
| `test_ekstrakcja_zwraca_liste_zadan` | Poprawna odpowiedź modelu → `200` i spójna struktura (`liczba_zadan` zgodna z długością listy) |
| `test_zly_json_zwraca_502` | Zepsuty JSON od modelu → `502` zamiast wyjątku 500 |

## Struktura projektu

```
ekstraktor/
├── main.py           # aplikacja FastAPI, modele, wywołanie modelu i endpoint /ekstrakcja
├── config.py         # ustawienia wczytywane z .env
├── test_main.py      # testy endpointu (model mockowany przez monkeypatch)
├── pyproject.toml    # zależności projektu
└── .env              # sekrety (poza repozytorium)
```

## Plan rozwoju

- [x] Podpięcie modelu LLM przez OpenRouter zamiast zaślepki
- [x] Obsługa nieprawidłowej odpowiedzi modelu (`502` na zły JSON i niezgodny schemat)
- [x] Test ścieżki błędnej z mockiem modelu
- [ ] Obsługa błędów sieciowych i limitów OpenRoutera (timeouty, `429`, brak kredytów)
- [ ] Nazwa modelu i parametry wywołania w konfiguracji, nie na stałe w kodzie
- [ ] Walidacja długości i pustego tekstu wejściowego
- [ ] Rozszerzenie struktury zadania o termin i osobę odpowiedzialną
- [ ] Wymuszenie formatu odpowiedzi po stronie API modelu zamiast polegania na promptcie

## Licencja

MIT
