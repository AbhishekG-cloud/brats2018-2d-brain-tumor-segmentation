"""
BraTS 2018 final dataset inspection
===================================

Purpose
-------
1. Recursively inventory all NIfTI files (.nii and .nii.gz).
2. Detect duplicate patient/modality files, missing modalities, unexpected NIfTI files,
   and files that cannot be associated with a recognised modality.
3. Record grade information only when it is explicit in the directory structure.
   A separate CSV lists the previously used 2013 ID mapping as PROVISIONAL;
   it is not treated as independently verified.
4. Generate visual FLAIR/segmentation overlays for selected patients for manual review.

This script is READ-ONLY with respect to the dataset. It does not resample, rename,
delete, rewrite, normalise, or modify any source image.

Dependencies:
    pip install nibabel numpy pandas matplotlib

Run:
    python final_dataset_inspection.py

Review the generated PNG overlays manually. The script cannot determine whether
an overlay is anatomically or clinically correct.
"""

from pathlib import Path
from collections import defaultdict
import re
import traceback

import nibabel as nib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

OUTPUT_DIR = Path("inspection_reports") / "final_audit"
OVERLAY_DIR = OUTPUT_DIR / "visual_overlays"

MODALITIES = ("flair", "t1", "t1ce", "t2", "seg")
MRI_MODALITIES = ("flair", "t1", "t1ce", "t2")

# These are the three patients used in the earlier visual inspection.
# If any are absent, the script selects available patients automatically.
PREFERRED_VISUAL_PATIENTS = (
    "Brats18_2013_0_1",
    "Brats18_2013_2_1",
    "Brats18_CBICA_AAB_1",
)

# Previously used local numeric-ID mapping. It is retained only as a
# PROVISIONAL cross-check and is NOT independent evidence of grade.
PROVISIONAL_HGG_IDS = {
    2, 3, 4, 5, 7, 10, 11, 12, 13, 14,
    17, 18, 19, 20, 21, 22, 23, 25, 26, 27
}
PROVISIONAL_LGG_IDS = {
    0, 1, 6, 8, 9, 15, 16, 24, 28, 29
}


# ---------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------

def identify_nifti(path: Path):
    """Return (patient_id, modality) for recognised BraTS-style NIfTI names."""
    name = path.name
    lower = name.lower()

    if lower.endswith(".nii.gz"):
        stem = name[:-7]
    elif lower.endswith(".nii"):
        stem = name[:-4]
    else:
        return None, None

    for modality in MODALITIES:
        suffix = "_" + modality
        if stem.lower().endswith(suffix):
            patient = stem[:-len(suffix)]
            if patient:
                return patient, modality

    return None, None


def explicit_grade_from_path(path: Path):
    """Use only explicit HGG/LGG directory names; otherwise leave unknown."""
    parts = [part.upper() for part in path.parts]
    if "HGG" in parts:
        return "HGG", "directory_name"
    if "LGG" in parts:
        return "LGG", "directory_name"
    return "UNKNOWN", "not_explicit_in_directory_path"


def save_csv(rows, filename, columns=None):
    df = pd.DataFrame(rows, columns=columns)
    target = OUTPUT_DIR / filename
    df.to_csv(target, index=False)
    print(f"Saved: {target} ({len(df)} rows)")
    return df


# ---------------------------------------------------------------------
# INITIAL VALIDATION
# ---------------------------------------------------------------------

if not ROOT.exists():
    raise FileNotFoundError(
        f"Dataset root does not exist:\n{ROOT}\n"
        "Edit ROOT at the top of this script."
    )

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OVERLAY_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 78)
print("BRATS 2018 FINAL DATASET INSPECTION")
print("=" * 78)
print("Dataset root:", ROOT.resolve())
print("Output directory:", OUTPUT_DIR.resolve())
print("Source data will not be modified.")


# ---------------------------------------------------------------------
# 1. RECURSIVE NIFTI INVENTORY
# ---------------------------------------------------------------------

nifti_files = sorted(
    list(ROOT.rglob("*.nii")) + list(ROOT.rglob("*.nii.gz")),
    key=lambda p: str(p).lower()
)

inventory_rows = []
unrecognised_rows = []
groups = defaultdict(list)

for path in nifti_files:
    patient, modality = identify_nifti(path)
    grade, grade_source = explicit_grade_from_path(path)

    row = {
        "relative_path": str(path.relative_to(ROOT)),
        "filename": path.name,
        "patient_id": patient,
        "modality": modality,
        "extension": ".nii.gz" if path.name.lower().endswith(".nii.gz") else ".nii",
        "size_bytes": path.stat().st_size,
        "explicit_directory_grade": grade,
        "grade_source": grade_source,
    }
    inventory_rows.append(row)

    if patient is None or modality is None:
        unrecognised_rows.append(row)
    else:
        groups[(patient, modality)].append(path)

inventory_df = save_csv(
    inventory_rows,
    "recursive_nifti_inventory.csv"
)

save_csv(
    unrecognised_rows,
    "unrecognised_nifti_files.csv"
)


# ---------------------------------------------------------------------
# 2. DUPLICATE AND MISSING MODALITY AUDIT
# ---------------------------------------------------------------------

patient_ids = sorted({patient for patient, _ in groups})

duplicate_rows = []
for (patient, modality), paths in sorted(groups.items()):
    if len(paths) > 1:
        duplicate_rows.append({
            "patient_id": patient,
            "modality": modality,
            "number_of_files": len(paths),
            "paths": " || ".join(
                str(p.relative_to(ROOT)) for p in paths
            ),
            "issue": "Multiple files for same patient/modality",
        })

save_csv(duplicate_rows, "duplicate_patient_modality_files.csv")

patient_rows = []
for patient in patient_ids:
    present = {
        modality for (pid, modality), paths in groups.items()
        if pid == patient and paths
    }
    missing = sorted(set(MODALITIES) - present)

    patient_rows.append({
        "patient_id": patient,
        "flair_count": len(groups.get((patient, "flair"), [])),
        "t1_count": len(groups.get((patient, "t1"), [])),
        "t1ce_count": len(groups.get((patient, "t1ce"), [])),
        "t2_count": len(groups.get((patient, "t2"), [])),
        "seg_count": len(groups.get((patient, "seg"), [])),
        "missing_modalities": ", ".join(missing),
        "complete_exactly_one_each": (
            all(len(groups.get((patient, m), [])) == 1 for m in MODALITIES)
        ),
    })

patient_df = save_csv(
    patient_rows,
    "recursive_patient_modality_completeness.csv"
)


# ---------------------------------------------------------------------
# 3. EXPLICIT GRADE INVENTORY + PROVISIONAL 2013 CROSS-CHECK
# ---------------------------------------------------------------------

grade_rows = []
for patient in patient_ids:
    patient_paths = [
        path
        for (pid, _), paths in groups.items()
        if pid == patient
        for path in paths
    ]
    grades = sorted({
        explicit_grade_from_path(path)[0]
        for path in patient_paths
    })
    known = [grade for grade in grades if grade in {"HGG", "LGG"}]

    if len(known) == 1:
        grade = known[0]
        source = "explicit_directory_name"
    elif len(known) > 1:
        grade = "CONFLICT"
        source = "conflicting_directory_names"
    else:
        grade = "UNKNOWN"
        source = "no_explicit_grade_directory"

    grade_rows.append({
        "patient_id": patient,
        "grade_from_directory": grade,
        "grade_evidence": source,
    })

save_csv(grade_rows, "explicit_grade_inventory.csv")

provisional_rows = []
for patient in patient_ids:
    match = re.search(r"_2013_(\d+)_", patient)
    if not match:
        continue

    numeric_id = int(match.group(1))
    if numeric_id in PROVISIONAL_HGG_IDS:
        provisional_grade = "HGG"
        status = "PROVISIONAL_ONLY"
    elif numeric_id in PROVISIONAL_LGG_IDS:
        provisional_grade = "LGG"
        status = "PROVISIONAL_ONLY"
    else:
        provisional_grade = "UNMAPPED"
        status = "REVIEW"

    provisional_rows.append({
        "patient_id": patient,
        "numeric_2013_id": numeric_id,
        "provisional_grade_from_previous_hardcoded_mapping": provisional_grade,
        "verification_status": status,
        "warning": (
            "Hardcoded mapping; source not independently verified. "
            "Do not treat as authoritative clinical metadata."
        ),
    })

save_csv(provisional_rows, "provisional_2013_grade_mapping.csv")


# ---------------------------------------------------------------------
# 4. VISUAL FLAIR/SEGMENTATION ALIGNMENT REVIEW
# ---------------------------------------------------------------------

available_patients = set(patient_ids)
visual_patients = [
    p for p in PREFERRED_VISUAL_PATIENTS if p in available_patients
]

if len(visual_patients) < 3:
    for patient in patient_ids:
        if patient not in visual_patients:
            visual_patients.append(patient)
        if len(visual_patients) == 3:
            break

visual_rows = []

for patient in visual_patients:
    flair_paths = groups.get((patient, "flair"), [])
    seg_paths = groups.get((patient, "seg"), [])

    if len(flair_paths) != 1 or len(seg_paths) != 1:
        visual_rows.append({
            "patient_id": patient,
            "status": "SKIPPED",
            "reason": (
                f"Need exactly one FLAIR and one segmentation; "
                f"found FLAIR={len(flair_paths)}, SEG={len(seg_paths)}"
            ),
        })
        continue

    try:
        flair_img = nib.load(str(flair_paths[0]))
        seg_img = nib.load(str(seg_paths[0]))

        # Read-only loading; no resampling or geometry modification.
        flair = np.asarray(flair_img.dataobj)
        seg = np.asarray(seg_img.dataobj)

        shape_match = flair.shape == seg.shape
        affine_match = np.allclose(
            flair_img.affine, seg_img.affine, atol=1e-5, rtol=0
        )

        if not shape_match:
            visual_rows.append({
                "patient_id": patient,
                "status": "GEOMETRY_MISMATCH",
                "reason": f"FLAIR shape {flair.shape}; SEG shape {seg.shape}",
            })
            continue

        tumour_counts = np.count_nonzero(seg, axis=(0, 1))
        slice_idx = int(np.argmax(tumour_counts))

        flair_slice = np.rot90(flair[:, :, slice_idx])
        seg_slice = np.rot90(seg[:, :, slice_idx])

        fig, axes = plt.subplots(1, 3, figsize=(15, 5))

        axes[0].imshow(flair_slice, cmap="gray")
        axes[0].set_title("FLAIR MRI")

        axes[1].imshow(seg_slice, cmap="tab10", vmin=0, vmax=4)
        axes[1].set_title("Segmentation mask")

        axes[2].imshow(flair_slice, cmap="gray")
        axes[2].imshow(
            np.ma.masked_where(seg_slice == 0, seg_slice),
            cmap="jet",
            alpha=0.45,
            vmin=1,
            vmax=4,
        )
        axes[2].set_title("FLAIR + segmentation overlay")

        for ax in axes:
            ax.axis("off")

        fig.suptitle(
            f"{patient} | Axial slice {slice_idx} | "
            f"Affine match: {affine_match}",
            fontsize=11,
        )
        fig.tight_layout()

        output_png = OVERLAY_DIR / f"{patient}_visual_alignment.png"
        fig.savefig(output_png, dpi=160, bbox_inches="tight")
        plt.close(fig)

        visual_rows.append({
            "patient_id": patient,
            "status": "GENERATED_FOR_MANUAL_REVIEW",
            "slice_index": slice_idx,
            "flair_shape": str(flair.shape),
            "seg_shape": str(seg.shape),
            "shape_match": shape_match,
            "affine_match": affine_match,
            "overlay_file": str(output_png),
            "reason": (
                "Open the PNG and manually inspect anatomical alignment. "
                "Script does not certify clinical correctness."
            ),
        })

    except Exception as exc:
        visual_rows.append({
            "patient_id": patient,
            "status": "ERROR",
            "reason": repr(exc),
        })

save_csv(visual_rows, "visual_alignment_review_index.csv")


# ---------------------------------------------------------------------
# 5. SUMMARY AND LIMITATIONS
# ---------------------------------------------------------------------

duplicate_count = len(duplicate_rows)
unrecognised_count = len(unrecognised_rows)
incomplete_count = (
    int((~patient_df["complete_exactly_one_each"]).sum())
    if not patient_df.empty else 0
)

print("\n" + "=" * 78)
print("FINAL AUDIT SUMMARY")
print("=" * 78)
print("All NIfTI files found recursively:", len(nifti_files))
print("Recognised patient IDs:", len(patient_ids))
print("Unrecognised NIfTI files:", unrecognised_count)
print("Duplicate patient/modality groups:", duplicate_count)
print("Patients without exactly one of each 5 modalities:", incomplete_count)
print("Visual overlays generated:", sum(
    row.get("status") == "GENERATED_FOR_MANUAL_REVIEW"
    for row in visual_rows
))
print("Visual overlay folder:", OVERLAY_DIR.resolve())

print("\nIMPORTANT INTERPRETATION")
print("- A duplicate means multiple files map to the same patient/modality.")
print("- Do not delete duplicates automatically; inspect paths and provenance.")
print("- Directory-derived HGG/LGG labels are recorded only when explicit.")
print("- The 2013 hardcoded mapping is labelled provisional, not verified.")
print("- Visual overlays require human review.")
print("- This script cannot authenticate the Kaggle copy as an original CBICA release.")
print("- No source data were modified.")

print("\nReports saved under:", OUTPUT_DIR.resolve())
print("=" * 78)
