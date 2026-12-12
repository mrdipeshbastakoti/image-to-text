"""Compare OCR with manually specified reference words."""
import csv
from pathlib import Path
from image_to_text import read_image


def word_errors(reference, output):
    # Each cell counts the fewest insertions, deletions and substitutions.
    expected, actual = reference.split(), output.split()
    previous = list(range(len(actual) + 1))
    for row, word in enumerate(expected, 1):
        current = [row]
        for col, observed in enumerate(actual, 1):
            current.append(min(current[-1] + 1, previous[col] + 1,
                               previous[col - 1] + (word != observed)))
        previous = current
    return previous[-1]


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    rows = []
    for image in sorted((root / "inputs").glob("*.png")):
        ref = (root / "references" / (image.stem + ".txt")).read_text(encoding="utf-8")
        folder = root / "outputs" / image.stem
        processed = read_image(image, folder)
        raw = (folder / "original.txt").read_text(encoding="utf-8")
        rows.append([image.stem, len(ref.split()), word_errors(ref, raw), word_errors(ref, processed)])
    with (root / "results.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["condition", "reference_words", "original_errors", "processed_errors"])
        writer.writerows(rows)
    print(*rows, sep="\n")
