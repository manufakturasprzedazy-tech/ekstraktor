from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ValidationError
from config import Ustawienia
from openai import AsyncOpenAI
import json

app = FastAPI()
ustawienia = Ustawienia()

class DaneWejsciowe(BaseModel):
    tekst: str

class WynikEkstrakcji(BaseModel):
    zadania: list[str]
    liczba_zadan: int

klient = AsyncOpenAI(
    base_url='https://openrouter.ai/api/v1',
    api_key=ustawienia.openrouter_api_key,
)

async def wolaj_model(tekst: str) -> str:
    prompt = f"""Wyciągnij zadania z poniższego tekstu. Zwróć tylko JSON w formacie: {{"zadania": [...], "liczba_zadan": ...}}
    Ma to być czysty JSON Bez ```, bez markdown, bez komentarzy, bez wyjaśnień.
    Tekst:
    {tekst}"""
    odpowiedz = await klient.chat.completions.create(
        model="qwen/qwen3.6-flash",
        messages=[
            {"role": "user", "content": prompt }
        ]
    )
    tresc = odpowiedz.choices[0].message.content
    return tresc

@app.post("/ekstrakcja", response_model=WynikEkstrakcji)
async def ekstrahuj_zadania(dane: DaneWejsciowe):
    surowy = await wolaj_model(dane.tekst)
    try:
        dane_dict = json.loads(surowy)
        wynik = WynikEkstrakcji.model_validate(dane_dict)
    except json.JSONDecodeError:
        raise HTTPException(status_code=502, detail="Błąd struktury JSON")
    except ValidationError:
        raise HTTPException(status_code=502,detail="Błąd walidacji struktury")    
    return wynik
