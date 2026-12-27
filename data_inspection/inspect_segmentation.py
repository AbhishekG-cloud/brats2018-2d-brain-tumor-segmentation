
from pathlib import Path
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

PATIENTS = [
    "Brats18_2013_0_1",
    "Brats18_2013_10_1",
    "Brats18_2013_11_1"
]

EXPECTED_LABELS = {0, 1, 2, 4}
TUMOUR_LABELS = {1, 2, 4}

results = []

# ==========================================
# SEGMENTATION INSPECTION
# ==========================================

for patient in PATIENTS:

    print("\n" + "=" * 65)
    print(f"PATIENT: {patient}")
    print("=" * 65)

    seg_path = ROOT / f"{patient}_seg.nii"

    if not seg_path.exists():
        print("ERROR: Segmentation file not found.")
        continue

    try:

        img = nib.load(str(seg_path))
        data = np.asanyarray(img.dataobj)

        unique_labels, voxel_counts = np.unique(
            data,
            return_counts=True
        )

        total_voxels = data.size

        observed_labels = set(unique_labels.tolist())

        unexpected_labels = (
            observed_labels - EXPECTED_LABELS
        )

        missing_tumour_labels = (
            TUMOUR_LABELS - observed_labels
        )

        empty_mask = not np.any(data)

        print("\nUnique labels:", unique_labels.tolist())

        print("\nVoxel distribution:")

        label_distribution = {}

        for label, count in zip(
            unique_labels,
            voxel_counts
        ):

            percentage = (count / total_voxels) * 100

            label_distribution[int(label)] = int(count)

            print(
                f"Label {int(label)}: "
                f"{int(count):,} voxels "
                f"({percentage:.4f}%)"
            )

        print("\nUnexpected labels:", sorted(unexpected_labels))

        print(
            "Missing tumour subregions:",
            sorted(missing_tumour_labels)
        )

        print("Empty segmentation:", empty_mask)

        results.append({

            "patient": patient,

            "unique_labels": str(
                unique_labels.tolist()
            ),

            "background_voxels": int(
                np.count_nonzero(data == 0)
            ),

            "NCR_NET_voxels": int(
                np.count_nonzero(data == 1)
            ),

            "ED_voxels": int(
                np.count_nonzero(data == 2)
            ),

            "ET_voxels": int(
                np.count_nonzero(data == 4)
            ),

            "unexpected_labels": str(
                sorted(unexpected_labels)
            ),

            "missing_tumour_labels": str(
                sorted(missing_tumour_labels)
            ),

            "empty_mask": empty_mask,

            "total_voxels": total_voxels

        })

    except Exception as e:

        print("ERROR:", str(e))

# ==========================================
# SAVE REPORT
# ==========================================

df = pd.DataFrame(results)

output_file = (
    OUTPUT_DIR / "segmentation_sample_integrity.csv"
)

df.to_csv(output_file, index=False)

print("\n" + "=" * 65)
print("SEGMENTATION INSPECTION SUMMARY")
print("=" * 65)

print(df.to_string(index=False))

print("\nPatients inspected:", len(df))

print(
    "Unexpected-label patients:",
    sum(df["unexpected_labels"] != "[]")
)

print(
    "Empty masks:",
    df["empty_mask"].sum()
)

print(f"\nReport saved: {output_file}")
