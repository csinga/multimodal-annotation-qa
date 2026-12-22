"""Image, audio and caption quality checks."""

from collections import Counter
import math
import re
import unicodedata

import numpy as np
from scipy.optimize import linear_sum_assignment


def area(b):
    x, y, right, bottom = b
    if not all(map(math.isfinite, b)) or x < 0 or y < 0 or x >= right or y >= bottom:
        raise ValueError("Invalid box coordinates")
    return (right - x) * (bottom - y)


def iou(a, b):
    overlap = math.prod(max(0, min(a[i+2], b[i+2])-max(a[i], b[i])) for i in (0, 1))
    return overlap / (area(a) + area(b) - overlap)


def words(text):
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text).casefold())


def edit_distance(source, target):
    row = list(range(len(target)+1))
    for i, token in enumerate(source, 1):
        current = [i]
        for j, candidate in enumerate(target, 1):
            current.append(min(row[j]+1, current[-1]+1, row[j-1]+(token != candidate)))
        row = current
    return row[-1]


def analyze(data):
    truth, predictions = data["objects"], data["predictions"]
    for o in truth + predictions:
        area(o["box"])
    score = np.zeros((len(truth), len(predictions)))
    for i, a in enumerate(truth):
        for j, b in enumerate(predictions):
            if a["label"] == b["label"]:
                score[i,j] = iou(a["box"], b["box"])
    # A full extra match outweighs any possible IoU tie-break.
    benefit = np.where(score >= 0.5, len(truth)+1+score, 0.0)
    rows, cols = linear_sum_assignment(benefit, maximize=True)
    matches = [(int(i),int(j),round(float(score[i,j]),3)) for i,j in zip(rows,cols) if score[i,j] >= .5]
    missing = [i for i in range(len(truth)) if i not in {p[0] for p in matches}]
    extras = [j for j in range(len(predictions)) if j not in {p[1] for p in matches}]
    duration = data["duration_s"]
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid media duration")
    issues, end, labels, text = [], 0, Counter(), []
    for i, cue in enumerate(data["cues"]):
        if not 0 <= cue["start"] < cue["end"] <= duration:
            issues.append([i, "outside timeline"])
        if cue["start"] < end:
            issues.append([i, "overlap or out of order"])
        end = max(end, cue["end"])
        labels[cue["language"]] += 1
        if cue["language"] != "sound":
            text.extend(words(cue["text"]))
    ref = words(data["transcript"])
    return dict(matches=matches, missed=missing, extra=extras, timing=issues,
                cue_counts=dict(labels), word_error_rate=round(edit_distance(ref,text)/len(ref),4) if ref else None)

def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = analyze(payload)
        output = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
