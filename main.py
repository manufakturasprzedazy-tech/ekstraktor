from fastapi import FastAPI
from pydantic import BaseModel
from config import Ustawienia

app = FastAPI()
ustawienia = Ustawienia()

class DaneWejsciowe(BaseModel):
    tekst: str

class WynikEkstrakcji(BaseModel):
    zadania: list[str]
    liczba_zadan: int

@app.post("/ekstrakcja", response_model=WynikEkstrakcji)
async def ekstrahuj_zadania(dane: DaneWejsciowe):
    zadanie=["wysłać maila do HR","poprawic webhook w n8n", "zadzwonic do klienta 10.08"]
    return WynikEkstrakcji(
        zadania=zadanie,
        liczba_zadan=len(zadanie)
    )