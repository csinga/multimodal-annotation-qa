# Image, audio and caption quality checks

A reviewer needs to know where an annotation failed. This tool aligns boxes by class, finds overlapping caption intervals, and compares a French and English transcript against a reference.

The fixture contains 1 duplicate detection, 1 caption timing issue and a word error rate of 14.3%.

## Run the example

Use Python 3.11 or 3.12 in a virtual environment. Run these commands from the repository root.

```sh
python -m pip install -r requirements.txt
python review.py
python review.py example.json -o report.json
python -m unittest -v
```

[Sample input](example.json) · [Example output](result.json) · [Implementation](review.py) · [Tests](test_review.py)

## How it works

Boxes are `[left, top, right, bottom]` in pixels. Use a common frame and image size. The assignment maximizes the number of same-label matches at IoU ≥ 0.5, then maximizes their total overlap. Each box can match once. Match triples contain zero-based reference and prediction indices plus IoU.

Caption times use seconds. Touching intervals are allowed. Sound cues participate in timing checks but stay out of the word comparison. Word error rate counts insertions, deletions and substitutions after case folding and punctuation removal.

## Interpretation and limits

This is an audit of exported metadata. Human reviewers judge translation, overlapping speakers, readability and whether annotations agree with the original recording. The example is invented.

Author · Cedric Singa
