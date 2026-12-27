
from pathlib import Path
from collections import Counter

import nibabel as nib
import numpy as np
import pandas as pd

# ==========================================
# CONFIGURATION
# ==========================================

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

OUTPUT_DIR = Path("inspection_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

EXPECTED_LABELS = {0, 1, 2, 4}
TUMOUR_LABELS = {1, 2, 4}

# ==========================================
# DISCOVER SEGMENTATION FILES
# ==========================================

seg_files = sorted(ROOT.rglob("*_seg.nii"))

results = []

print("=" * 65)
print("FULL DATASET SEGMENTATION AUDIT")
print("=" * 65)

print("Segmentation files found:", len(seg_files))

# ==========================================
# INSPECT EVERY MASK
# ==========================================

for index, file in enumerate(seg_files, start=1):

    patient = file.name.removesuffix("_seg.nii")

    record = {
        "patient": patient,
        "readable": False,
        "dtype": None,
        "unique_labels": None,
        "unexpected_labels": None,
        "empty_mask": None,
        "missing_tumour_labels": None,
        "background_voxels": None,
        "ncr_net_voxels": None,
        "ed_voxels": None,
        "et_voxels": None,
        "total_voxels": None,
        "error": None
    }

    try:

        img = nib.load(str(file))
        data = np.asanyarray(img.dataobj)

        labels = set(np.unique(data).tolist())

        unexpected = labels - EXPECTED_LABELS

        missing_tumour = TUMOUR_LABELS - labels

        record.update({

            "readable": True,

            "dtype": str(data.dtype),

            "unique_labels": str(sorted(labels)),

            "unexpected_labels": str(sorted(unexpected)),

            "empty_mask": not np.any(data),

            "missing_tumour_labels": str(
                sorted(missing_tumour)
            ),

            "background_voxels": int(
                np.count_nonzero(data == 0)
            ),

            "ncr_net_voxels": int(
                np.count_nonzero(data == 1)
            ),

            "ed_voxels": int(
                np.count_nonzero(data == 2)
            ),

            "et_voxels": int(
                np.count_nonzero(data == 4)
            ),

            "total_voxels": int(data.size)

        })

    except Exception as e:

        record["error"] = str(e)

    results.append(record)

    if index % 25 == 0 or index == len(seg_files):
        print(f"Processed {index}/{len(seg_files)}")

# ==========================================
# CREATE REPORT
# ==========================================

df = pd.DataFrame(results)

output_file = (
    OUTPUT_DIR / "full_segmentation_integrity.csv"
)

df.to_csv(output_file, index=False)

# ==========================================
# SUMMARY
# ==========================================

readable = df["readable"].sum()

unreadable = len(df) - readable

unexpected_count = sum(
    value != "[]" for value in df["unexpected_labels"]
    if isinstance(value, str)
)

empty_count = (
    df["empty_mask"].fillna(False).sum()
)

print("\n" + "=" * 65)
print("FULL SEGMENTATION AUDIT RESULTS")
print("=" * 65)

print("Total masks:", len(df))
print("Readable masks:", readable)
print("Unreadable masks:", unreadable)
print("Unexpected-label masks:", unexpected_count)
print("Empty masks:", empty_count)

print("\nObserved label distribution:")

label_frequency = Counter()

for value in df["unique_labels"].dropna():
    for label in eval(value):
        label_frequency[label] += 1

for label in sorted(label_frequency):
    print(f"Label {label}: present in {label_frequency[label]} masks")

print("\nMissing tumour subregions:")

for label in [1, 2, 4]:

    count = sum(
        label in eval(value)
        for value in df["unique_labels"].dropna()
    )

    print(
        f"Label {label}: absent in {len(df) - count} masks"
    )

print("\nReport saved:", output_file)
