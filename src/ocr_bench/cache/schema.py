from __future__ import annotations
from typing import Optional, List, Dict, Any, Literal, Tuple
from pydantic import BaseModel

class BBox(BaseModel):
    x: float
    y: float
    w: float
    h: float

class Polygon(BaseModel):
    points: List[Tuple[float, float]]

class OCRInstance(BaseModel):
    bbox: Optional[BBox] = None
    polygon: Optional[Polygon] = None
    text: Optional[str] = None
    score: Optional[float] = None
    language: Optional[str] = None

class OCRPrediction(BaseModel):
    instances: List[OCRInstance]
    full_text: Optional[str] = None
    extra: Dict[str, Any] = {}

class OCRGroundTruth(BaseModel):
    instances: List[OCRInstance]
    full_text: Optional[str] = None
    extra: Dict[str, Any] = {}

class OCRSample(BaseModel):
    id: str
    image_path: str
    split: Literal["train","val","test","unsplit"] = "unsplit"
    language: Optional[str] = None
    gt: Optional[OCRGroundTruth] = None
    meta: Dict[str, Any] = {}