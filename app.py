"""
Thai National ID Card Reader Agent
A simple local desktop agent for reading Thai National ID cards.
Runs on localhost (127.0.0.1) port 8181.
"""

import base64
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional


app = FastAPI(title="Thai ID Card Reader Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Response Models ----------

class HealthResponse(BaseModel):
    status: str
    readerConnected: bool


class CardData(BaseModel):
    citizenId: str
    fullNameTh: str
    fullNameEn: str
    birthDate: str
    gender: str
    address: str
    photoBase64: str


class ReadCardSuccess(BaseModel):
    success: bool = True
    data: CardData


class ReadCardError(BaseModel):
    success: bool = False
    message: str


# ---------- Helpers ----------

def is_reader_connected() -> bool:
    """Check if a smart card reader is physically connected."""
    try:
        from smartcard.System import readers
        return len(readers()) > 0
    except Exception:
        return False


def read_thai_id_card() -> dict:
    """
    Read data from a Thai National ID card.
    Returns a dict with card data or raises an exception on failure.
    """
    from pythaiidcard import ThaiIDCardReader

    reader = ThaiIDCardReader()

    with reader.card_session():
        card = reader.read_card(include_photo=True)

        # Encode photo to Base64
        photo_b64 = ""
        if card.photo:
            photo_b64 = base64.b64encode(card.photo).decode("utf-8")

        return {
            "citizenId": card.cid or "",
            "fullNameTh": card.thai_fullname or "",
            "fullNameEn": card.english_fullname or "",
            "birthDate": str(card.date_of_birth) if card.date_of_birth else "",
            "gender": card.gender_text or "",
            "address": card.address or "",
            "photoBase64": photo_b64,
        }


# ---------- Endpoints ----------

@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        readerConnected=is_reader_connected(),
    )


@app.get("/read-card")
def read_card():
    if not is_reader_connected():
        return ReadCardError(message="No card reader detected")

    try:
        card_data = read_thai_id_card()
        return ReadCardSuccess(data=CardData(**card_data))
    except Exception as e:
        error_msg = str(e).strip()
        if not error_msg:
            error_msg = "Card not found"
        return ReadCardError(message=error_msg)


# ---------- Entry Point (for PyInstaller EXE) ----------

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8181)
