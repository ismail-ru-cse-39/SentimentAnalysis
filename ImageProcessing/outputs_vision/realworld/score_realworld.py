"""Score saved leaf models on the team's photographs. No training."""

import argparse
import csv
import gc
import json
import traceback
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from torchvision import models, transforms

ROOT = Path(__file__).resolve().parents[3]
PHOTO_ROOT = ROOT / "ImageProcessing" / "RealWorldImage"
CKPT_DIR = ROOT / "ImageProcessing" / "outputs_vision"
OUT_DIR = CKPT_DIR / "realworld"
CLASS_NAMES = ["Damaged", "Healthy", "Wilting", "Yellowing"]
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}

EVAL_TF = transforms.Compose(
    [
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]
)


def activation_layer(name):
    if name == "relu":
        return nn.ReLU(inplace=True)
    if name == "sigmoid":
        return nn.Sigmoid()
    raise ValueError(name)


class CustomCNN(nn.Module):
    def __init__(self, num_blocks=4, activation="relu", num_classes=4, dropout=0.4):
        super().__init__()
        channels = [32, 64, 128, 256][:num_blocks]
        layers = []
        in_channels = 3
        for out_channels in channels:
            layers.extend(
                [
                    nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1, bias=False),
                    nn.BatchNorm2d(out_channels),
                    activation_layer(activation),
                    nn.MaxPool2d(2),
                ]
            )
            in_channels = out_channels
        self.features = nn.Sequential(*layers)
        self.head = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Dropout(dropout),
            nn.Linear(in_channels, 128),
            activation_layer(activation),
            nn.Linear(128, num_classes),
        )

    def forward(self, x):
        return self.head(self.features(x))


def build_pretrained(name, num_classes=4):
    """Same head replacement as the notebook. Weights come from the checkpoint."""
    if name == "VGG16":
        model = models.vgg16(weights=None)
        in_features = model.classifier[-1].in_features
        model.classifier[-1] = nn.Linear(in_features, num_classes)
    elif name == "ResNet50":
        model = models.resnet50(weights=None)
        in_features = model.fc.in_features
        model.fc = nn.Sequential(nn.Dropout(0.3), nn.Linear(in_features, num_classes))
    elif name == "MobileNetV2":
        model = models.mobilenet_v2(weights=None)
        in_features = model.classifier[-1].in_features
        model.classifier[-1] = nn.Linear(in_features, num_classes)
    elif name == "EfficientNetB0":
        model = models.efficientnet_b0(weights=None)
        in_features = model.classifier[-1].in_features
        model.classifier[-1] = nn.Linear(in_features, num_classes)
    else:
        raise ValueError(name)
    return model


def collect_images():
    rows = []
    counts = {}
    for name in CLASS_NAMES:
        folder = PHOTO_ROOT / name
        if not folder.is_dir():
            counts[name] = 0
            continue
        files = sorted(
            p
            for p in folder.iterdir()
            if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES and not p.name.startswith(".")
        )
        counts[name] = len(files)
        for path in files:
            rows.append((path, name))
    return rows, counts


def release(model, device):
    del model
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()
    if device.type == "mps":
        torch.mps.empty_cache()


def score_model(model_key):
    rows, counts = collect_images()
    if not rows:
        raise RuntimeError(f"No photographs under {PHOTO_ROOT}")
    device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    if model_key == "CustomCNN":
        model = CustomCNN(num_blocks=4, activation="relu", num_classes=4, dropout=0.4)
        ckpt = CKPT_DIR / "cnn_final.pth"
    else:
        model = build_pretrained(model_key)
        ckpt = CKPT_DIR / f"{model_key}.pth"
    state = torch.load(ckpt, map_location="cpu", weights_only=True)
    model.load_state_dict(state)
    del state
    model.to(device)
    model.eval()

    predictions = []
    y_true = []
    y_pred = []
    with torch.no_grad():
        for path, true_name in rows:
            image = Image.open(path).convert("RGB")
            tensor = EVAL_TF(image).unsqueeze(0).to(device)
            logits = model(tensor)
            if logits.shape[-1] != 4:
                raise RuntimeError(f"{model_key} returned {tuple(logits.shape)}, expected 4 logits")
            probabilities = torch.softmax(logits, dim=1)[0]
            pred_index = int(torch.argmax(logits, dim=1).item())
            pred_name = CLASS_NAMES[pred_index]
            confidence = float(probabilities[pred_index].item())
            predictions.append(
                {
                    "filename": path.name,
                    "true_class": true_name,
                    "predicted_class": pred_name,
                    "confidence": f"{confidence:.6f}",
                }
            )
            y_true.append(CLASS_NAMES.index(true_name))
            y_pred.append(pred_index)
            del tensor, logits, probabilities, image

    present = [i for i, name in enumerate(CLASS_NAMES) if counts[name] > 0]
    accuracy = float(accuracy_score(y_true, y_pred))
    macro_f1 = float(f1_score(y_true, y_pred, labels=present, average="macro", zero_division=0))
    per_class = f1_score(y_true, y_pred, labels=present, average=None, zero_division=0)
    per_class_f1 = {CLASS_NAMES[i]: float(score) for i, score in zip(present, per_class)}
    matrix = confusion_matrix(y_true, y_pred, labels=list(range(4)))
    confusion = []
    for true_i, true_name in enumerate(CLASS_NAMES):
        for pred_i, pred_name in enumerate(CLASS_NAMES):
            confusion.append(
                {
                    "true_class": true_name,
                    "predicted_class": pred_name,
                    "count": int(matrix[true_i, pred_i]),
                }
            )

    result = {
        "model": model_key,
        "checkpoint": ckpt.name,
        "status": "ok",
        "device": device.type,
        "n": len(rows),
        "counts": counts,
        "classes_present": [CLASS_NAMES[i] for i in present],
        "accuracy": accuracy,
        "macro_f1": macro_f1,
        "per_class_f1": per_class_f1,
        "confusion": confusion,
        "predictions": predictions,
    }
    write_model_outputs(result)
    release(model, device)
    print(json.dumps({k: result[k] for k in ("model", "device", "n", "accuracy", "macro_f1", "per_class_f1", "counts")}))
    return result


def write_model_outputs(result):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pred_path = OUT_DIR / f"predictions_{result['model']}.csv"
    with pred_path.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["filename", "true_class", "predicted_class", "confidence"]
        )
        writer.writeheader()
        if result["status"] == "ok":
            writer.writerows(result["predictions"])
    (OUT_DIR / f"result_{result['model']}.json").write_text(json.dumps(result, indent=2))


def write_failure(model_key, message):
    rows, counts = collect_images()
    result = {
        "model": model_key,
        "checkpoint": "cnn_final.pth" if model_key == "CustomCNN" else f"{model_key}.pth",
        "status": "failed",
        "error": message,
        "device": "mps" if torch.backends.mps.is_available() else "cpu",
        "n": len(rows),
        "counts": counts,
        "classes_present": [name for name in CLASS_NAMES if counts.get(name, 0) > 0],
        "accuracy": None,
        "macro_f1": None,
        "per_class_f1": {},
        "confusion": [],
        "predictions": [],
    }
    write_model_outputs(result)
    print(json.dumps({"model": model_key, "status": "failed", "error": message}))


def aggregate():
    order = ["CustomCNN", "VGG16", "ResNet50", "MobileNetV2", "EfficientNetB0"]
    summary_path = OUT_DIR / "summary.csv"
    confusion_path = OUT_DIR / "confusion_counts.csv"
    fieldnames = [
        "model",
        "status",
        "n",
        "accuracy",
        "macro_f1",
        "classes_present",
        "f1_Damaged",
        "f1_Healthy",
        "f1_Wilting",
        "f1_Yellowing",
        "n_Damaged",
        "n_Healthy",
        "n_Wilting",
        "n_Yellowing",
        "device",
        "error",
    ]
    summaries = []
    confusion_rows = []
    for model_key in order:
        path = OUT_DIR / f"result_{model_key}.json"
        if not path.exists():
            summaries.append(
                {
                    "model": model_key,
                    "status": "failed",
                    "n": "",
                    "accuracy": "",
                    "macro_f1": "",
                    "classes_present": "",
                    "f1_Damaged": "",
                    "f1_Healthy": "",
                    "f1_Wilting": "",
                    "f1_Yellowing": "",
                    "n_Damaged": "",
                    "n_Healthy": "",
                    "n_Wilting": "",
                    "n_Yellowing": "",
                    "device": "",
                    "error": "no result file; process did not finish",
                }
            )
            continue
        result = json.loads(path.read_text())
        counts = result.get("counts") or {}
        per_class = result.get("per_class_f1") or {}
        summaries.append(
            {
                "model": model_key,
                "status": result["status"],
                "n": result.get("n", ""),
                "accuracy": "" if result.get("accuracy") is None else f"{result['accuracy']:.6f}",
                "macro_f1": "" if result.get("macro_f1") is None else f"{result['macro_f1']:.6f}",
                "classes_present": " ".join(result.get("classes_present") or []),
                "f1_Damaged": "" if "Damaged" not in per_class else f"{per_class['Damaged']:.6f}",
                "f1_Healthy": "" if "Healthy" not in per_class else f"{per_class['Healthy']:.6f}",
                "f1_Wilting": "" if "Wilting" not in per_class else f"{per_class['Wilting']:.6f}",
                "f1_Yellowing": "" if "Yellowing" not in per_class else f"{per_class['Yellowing']:.6f}",
                "n_Damaged": counts.get("Damaged", 0),
                "n_Healthy": counts.get("Healthy", 0),
                "n_Wilting": counts.get("Wilting", 0),
                "n_Yellowing": counts.get("Yellowing", 0),
                "device": result.get("device", ""),
                "error": result.get("error", ""),
            }
        )
        for row in result.get("confusion") or []:
            confusion_rows.append({"model": model_key, **row})
    with summary_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(summaries)
    with confusion_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["model", "true_class", "predicted_class", "count"])
        writer.writeheader()
        writer.writerows(confusion_rows)
    print(f"wrote {summary_path}")
    print(f"wrote {confusion_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["CustomCNN", "VGG16", "ResNet50", "MobileNetV2", "EfficientNetB0"])
    parser.add_argument("--aggregate", action="store_true")
    parser.add_argument("--out-dir", type=Path, default=None)
    args = parser.parse_args()
    global OUT_DIR
    if args.out_dir is not None:
        OUT_DIR = args.out_dir
    if args.aggregate:
        aggregate()
        return
    if not args.model:
        parser.error("pass --model or --aggregate")
    try:
        score_model(args.model)
    except Exception:
        write_failure(args.model, traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
