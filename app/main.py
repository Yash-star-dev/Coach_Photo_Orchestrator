
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
import imghdr
import os

from app.schemas import VisionResponse, CoachResponse
from app.utils import simulate_vision, find_canonical, scale_macros, save_upload_file

app = FastAPI(title="Coach Photo Orchestrator - Mini Project")

MAX_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED = {"jpeg", "png", "webp"}

def validate_image(file: UploadFile, data: bytes):
    """
    Validate uploaded image.

    Checks file size (max 10MB) and type (jpg, jpeg, png, webp).  
    Uses imghdr detection or falls back to file extension.

    Raises HTTPException:
        413 if file too large
        400 if unsupported image type
    """

    if len(data) > MAX_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 10MB)")
    kind = imghdr.what(None, h=data)
    if kind is None:
        # fallback to extension check
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in (".jpg", ".jpeg", ".png", ".webp"):
            raise HTTPException(status_code=400, detail="Unsupported image type")
    else:
        if kind not in ALLOWED:
            raise HTTPException(status_code=400, detail=f"Unsupported image type: {kind}")

app = FastAPI(title="Coach Photo Orchestrator API")

@app.get("/")
def read_root():
    return {"message": "Hello! API is working. Use /docs to test endpoints."}
@app.post("/api/vision/upload", response_model=VisionResponse, tags=['Vision Uploads'])
async def vision_upload(file: UploadFile = File(...)):
    data = await file.read()
    validate_image(file, data)
    # simulate vision
    foodList, telemetry = simulate_vision(data)
    return {"foodList": foodList, "telemetry": telemetry}

@app.post("/api/coach/photo", response_model=CoachResponse, tags=['Coach photo'])
async def coach_photo(file: UploadFile = File(...), mealSlot: str = Form("lunch")):
    """
    Upload a meal photo, analyze food items, and return nutrition info.

    Parameters:
        file: Uploaded image file
        mealSlot: Meal slot name (default: 'lunch')

    Returns:
        JSON with mealId, mealSlot, items (with ingredients/macros), totals, remainingDaily, and coachReply.
    """
    data = await file.read()
    validate_image(file, data)
    saved = save_upload_file(data, file.filename)
    foodList, telemetry = simulate_vision(data)
    items = []
    totals = {"calories":0,"protein":0,"carbs":0,"fat":0,"fiber":0}
    for it in foodList:
        canon = find_canonical(it["name"])
        if not canon:
            ingredients = []
            macros = {"calories":0,"protein":0,"carbs":0,"fat":0,"fiber":0}
        else:
            ingredients = canon.get("ingredients", [])
            macros = scale_macros(canon["macros_per_100g"], it["grams"])
        for k,v in macros.items():
            totals[k] = round(totals.get(k,0) + v,1)
        items.append({
            "name": it["name"],
            "grams": it["grams"],
            "confidence": it["confidence"],
            "tags": it.get("tags", []),
            "ingredients": ingredients,
            "macros": macros
        })
    remaining = {
        "calories": 1800 - totals["calories"],
        "protein": 110 - totals["protein"],
        "carbs": 200 - totals["carbs"],
        "fat": 60 - totals["fat"],
        "fiber": 25 - totals["fiber"]
    }
    coachReply = "Great protein hit!" if totals["protein"] > 25 else "Nice balanced meal!"
    mealId = os.path.basename(saved)
    return {
        "mealId": mealId,
        "mealSlot": mealSlot,
        "items": items,
        "totals": totals,
        "remainingDaily": remaining,
        "coachReply": coachReply
    }
