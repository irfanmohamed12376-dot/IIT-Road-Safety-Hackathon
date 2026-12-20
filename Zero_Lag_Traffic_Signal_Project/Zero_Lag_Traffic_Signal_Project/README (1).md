# AI Model

## Model used

The prototype uses a **pretrained YOLOv8 nano model** (`yolov8n.pt`) trained on the
COCO dataset. No custom-trained weights are included in this repository.

## How the weights are obtained

The first time `main.py` runs, the Ultralytics library downloads `yolov8n.pt`
automatically to its cache. This requires an internet connection once. Alternatively,
download the file manually from the Ultralytics releases page and place it in the
project root, then leave `MODEL_PATH = "yolov8n.pt"` in `Source_Code/config.py`.

## Classes used

Only these COCO classes are counted as vehicles (IDs set in `Source_Code/config.py`):

| COCO ID | Class      |
|---------|------------|
| 2       | car        |
| 3       | motorcycle |
| 5       | bus        |
| 7       | truck      |

Persons, bicycles and other classes are detected by the model but ignored by the counter.
Bicycle riders and pedestrians are **not** counted or classified as separate road users.

## Limitations of the model choice

- The COCO model was not trained on any particular intersection, camera angle or lighting.
- Detection accuracy has **not** been measured on this project's footage. See
  `Documentation/Testing_and_Results.md`.
- A custom model trained on local traffic could be substituted by changing `MODEL_PATH`,
  but this has not been done or tested.
