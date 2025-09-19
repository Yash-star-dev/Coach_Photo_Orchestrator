
from pydantic import BaseModel
from typing import List, Dict, Any

class VisionItem(BaseModel):
    name: str
    grams: int
    confidence: float
    tags: List[str] = []

class VisionResponse(BaseModel):
    foodList: List[VisionItem]
    telemetry: Dict[str, Any]

class ItemOut(BaseModel):
    name: str
    grams: int
    confidence: float
    tags: List[str]
    ingredients: List[str]
    macros: Dict[str, float]

class CoachResponse(BaseModel):
    mealId: str
    mealSlot: str
    items: List[ItemOut]
    totals: Dict[str, float]
    remainingDaily: Dict[str, float]
    coachReply: str
