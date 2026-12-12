# Image to Text

I built this prototype with friends during our fifth semester for Digital Image Processing at Dong-Eui University. We wanted to see whether cleaning up a photo before reading it could help us recover printed English text without typing it by hand.

Our biggest improvement came from a shadow across a page. With the same OCR settings, the shadowed sample went from **20 word errors to zero**. Tiny letters were much harder to recover. This is still a work in progress.

| Original | Grayscale | Adaptive threshold |
| --- | --- | --- |
| ![Notice under a simulated shadow](inputs/shadow.png) | ![Brightness across the page](outputs/shadow/grayscale.png) | ![Black text on a white background](outputs/shadow/binary.png) |

Compare the [raw reading](outputs/shadow/original.txt) with the [processed reading](outputs/shadow/binary.txt) and the [correct text](references/shadow.txt).

## What we learned

The [notebook](Image_to_Text.ipynb) records our local experiments in 12 checkpoints. We used RGB and grayscale histograms to see how the shadow spreads brightness values across a wider range. A single cutoff can mistake dark paper for ink. A local cutoff lets the decision change across the page.

We also tried brightness, contrast and gamma adjustments, averaged eight noisy images, and used a mask to crop text. These are separate experiments in checkpoints 10–12. The automated comparison uses only the steps below.

## What happens to an image?

1. Open a color image with OpenCV.
2. Convert its BGR pixels to grayscale (one brightness value per pixel).
3. Use adaptive thresholding to make a black-and-white image. It calculates a local threshold over a 41 × 41 neighborhood, with an adjustment of 12.
4. Save the original, grayscale, and binary images so the stages can be inspected.
5. Ask Tesseract to recognize the printed English text using page segmentation mode 6 (a single uniform block of text).
6. Optionally compare the OCR output with a manually typed reference using word-level edit distance.

The main command-line pipeline is in `image_to_text.py`; `evaluate.py` runs the experiment on the three included images and writes `results.csv`. The notebook presents the same work as small checkpoints, then shows related image-processing examples.

## Project contents

| File or folder | Purpose |
|---|---|
| `Image_to_Text.ipynb` | Step-by-step notebook with checkpoints and explanations |
| `image_to_text.py` | Processes one image and saves OCR output and intermediate images |
| `evaluate.py` | Runs the three-example comparison and calculates word errors |
| `inputs/` | Clear, shadowed, and small versions of the same printed sample |
| `references/` | Correct text used as the comparison target for each sample |
| `outputs/` | Example intermediate images, OCR text, and histogram/noise demonstrations |
| `results.csv` | Recorded word-error comparison for the three sample conditions |
| `tessdata/eng.traineddata` | English language data used by Tesseract |
| `requirements.txt` | Python packages used by the notebook and scripts |

## Set up once on Windows

Download and extract the repository or clone it with Git. Open **Anaconda Prompt** and replace the example path with your project folder.

```bat
cd /d "C:\path\to\image-to-text"
```

Create and activate a Python environment (you only create it once):

```bat
conda create -n dip -c conda-forge python=3.12 tesseract pip
conda activate dip
python -m pip install -r requirements.txt
```

If you already have a dip environment, activate it and install any missing packages. Use `conda install -c conda-forge tesseract` if the engine is missing. On later runs, just activate the environment and open the project folder.

The language data `eng.traineddata` is already in this project's `tessdata` folder. The Python environment and Tesseract program are separate: Python runs the project; Tesseract performs the text recognition.

In VS Code, install the Python and Jupyter extensions, then open this project folder, choose the `dip` Python interpreter (or notebook kernel), and open the integrated terminal. Activate the environment there with `conda activate dip` if it is not already active.

## Run the project

To reproduce the included comparison:

```bat
python evaluate.py
```

To process one image:

```bat
python image_to_text.py "inputs\shadow.png"
```

The script creates a folder such as `outputs/shadow/`. It saves `original.png`, `grayscale.png`, and `binary.png`, plus `original.txt` and `binary.txt`. Open `binary.txt` to see the extracted text.

For a personal image, put `my_photo.jpg` beside the notebook. Run this command from the project folder.

```bat
python image_to_text.py "my_photo.jpg"
```

Read `outputs/my_photo/binary.txt`. JPG and PNG both work. Reusing a filename stem replaces the previous output. No answer file is needed for this command.

**To score a new image**, save it as `inputs/my_photo.png` and type its correct text into `references/my_photo.txt` in UTF-8. Checkpoint 9 runs `evaluate.py`, which expects a matching reference for every PNG under `inputs/`. It calls `read_image()` from `image_to_text.py` and writes one row per image to [results.csv](results.csv). Scoring splits on whitespace and keeps punctuation and letter case.

For the notebook, open `Image_to_Text.ipynb`, select the same `dip` kernel, and run cells from top to bottom. Checkpoint 2 chooses the image path.

## Example experiment

The error count is the minimum number of word insertions, deletions, or substitutions needed to change the OCR output into the correct reference text. Lower is better.

| Image condition | Words in reference | Errors before thresholding | Errors after thresholding |
|---|---:|---:|---:|
| Clear | 22 | 0 | 0 |
| Shadow | 22 | 20 | 0 |
| Small | 22 | 20 | 19 |

This example shows that thresholding helped the shadowed sample, while it did not recover the tiny text. It is one small experiment, not a guarantee that preprocessing improves every image.

## A photograph outside the experiment

| Clothing label | Prepared crop |
| --- | --- |
| <img src="examples/clothing_label.jpg" width="210" alt="Tilted label on fabric"> | <img src="outputs/clothing_label/clean.png" width="210" alt="Straightened label with dark lettering"> |

The optional notebook example uses four manually chosen corners to straighten the label. We processed each line separately because the bottom line uses white letters on black. The [saved reading](outputs/clothing_label/clean.txt) says **FUTURE CLASSIC WEAR**. Those coordinates and cutoffs fit this photograph only.

## Limits

- This version is configured for **printed English** (`-l eng`). It is not a handwriting reader, and it does not translate text.
- A blurry, tilted, very small, decorative, or heavily textured image may produce errors. Crop the page and take a sharp, straight photo with good light.
- For large paragraphs, multiple columns, Korean, or handwriting, the OCR language/model and page-layout settings would need to change.
- `results.csv` is reproducible only when Tesseract and its settings behave compatibly with the recorded run.

## Troubleshooting

- **`ModuleNotFoundError: cv2` or `matplotlib`:** In the selected `dip` environment, run `python -m pip install -r requirements.txt`, then restart the notebook kernel.
- **Tesseract not found:** Install Tesseract and restart the terminal/VS Code so its executable can be found. The project includes English language data, but not the Tesseract executable.
- **`FileNotFoundError` for a reference:** Add a matching text file under `references/`, or run the single-image command instead of `evaluate.py`.
- **Wrong notebook kernel:** Use the kernel selector at the top right of the notebook and select the same environment where the packages were installed.

## License note

The sample text/images and code are provided for this class demonstration. The English Tesseract model is distributed separately under the license notice in `tessdata/COPYRIGHT.txt`.
