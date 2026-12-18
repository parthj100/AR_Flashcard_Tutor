"""Sends images to the OCR service. Used by run_ocr.py."""

from __future__ import annotations

import base64
import json
import time
import urllib.request
import urllib.error
from pathlib import Path

DEFAULT_OCR = "http://127.0.0.1:8766"


# low-level HTTP

def _post_json(url: str, body: dict, timeout: float = 60.0) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _get_json(url: str, timeout: float = 10.0) -> dict:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _img_to_data_url(img: Path) -> str:
    raw = img.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    suffix = img.suffix.lower().lstrip(".") or "jpeg"
    if suffix == "jpg":
        suffix = "jpeg"
    return f"data:image/{suffix};base64,{b64}"


# OCR calls

def ocr_health(endpoint: str = DEFAULT_OCR) -> dict:
    try:
        return {"ok": True, **_get_json(f"{endpoint.rstrip('/')}/health")}
    except (urllib.error.URLError, ConnectionError, OSError) as e:
        return {"ok": False, "error": str(e)}


def ocr_extract(img: Path, *, conf: float = 0.5, model: str | None = None,
                endpoint: str = DEFAULT_OCR, timeout: float = 120.0) -> dict:
    """model: "easyocr" (server default) or "pix2text"."""
    body = {"image": _img_to_data_url(img), "conf": conf}
    if model:
        body["model"] = model
    t0 = time.perf_counter()
    try:
        payload = _post_json(f"{endpoint.rstrip('/')}/ocr", body, timeout=timeout)
    except Exception as e:
        return {"ok": False, "error": str(e), "wall_ms": (time.perf_counter() - t0) * 1000}
    wall_ms = (time.perf_counter() - t0) * 1000
    lines = payload.get("lines", [])
    confs = [ln["confidence"] for ln in lines]
    return {
        "ok": True,
        "model": payload.get("model"),
        "model_version": payload.get("model_version"),
        "wall_ms": wall_ms,
        "inference_ms": payload.get("inference_ms", 0.0),
        "image_size": payload.get("image_size", {}),
        "n_lines": len(lines),
        "mean_conf": (sum(confs) / len(confs)) if confs else 0.0,
        "raw_text": payload.get("raw_text", ""),
        "raw_output": payload.get("raw_output", ""),  # model's own format (LaTeX for Pix2Text)
        "plain_text": payload.get("plain_text", ""),  # LaTeX turned into plain text
        "lines": lines,
    }
