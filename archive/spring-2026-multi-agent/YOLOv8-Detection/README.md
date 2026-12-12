# YOLOv8 multi-object mode (Spring 2026, archived)

An extra scan mode from the Spring 2026 prototype. YOLO found each object in the camera frame and cut it
out, CLIP named each one, and the user picked one to make a flashcard. YOLO's built-in classes cover few
of the topics Lens used, so YOLO only found the objects and CLIP named them. The mode was removed in Fall
2026, when OCR became the only way to scan.

## Run

From `archive/spring-2026-multi-agent/`:

```bash
python3 -m pip install -r YOLOv8-Detection/requirements.txt
python3 YOLOv8-Detection/serve.py
```

The server runs on port 8765. `GET /health` reports the model, and `POST /detect` takes an image and
returns the boxes and cut-outs. On an M2 Mac one frame took about 215 ms.
