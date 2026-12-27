
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

OUTPUT_DIR = Path("inspection_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

MODALITIES = ["flair", "t1", "t1ce", "t2", "seg"]

# Discover patients from FLAIR filenames
PATIENTS = sorted({
    path.name.removesuffix("_flair.nii")
    for path in ROOT.glob("*_flair.nii")
})


# ============================================================
# AUDIT
# ============================================================

results = []
incomplete_patients = []
unreadable_files = []

print("=" * 70)
print("FULL DATASET GEOMETRY VALIDATION")
print("=" * 70)

print("Dataset root:", ROOT)
print("Patients discovered:", len(PATIENTS))


for patient_index, patient in enumerate(PATIENTS, start=1):

    print(f"\nProcessing {patient_index}/{len(PATIENTS)}: {patient}")

    images = {}

    for modality in MODALITIES:

        path = ROOT / f"{patient}_{modality}.nii"

        if not path.exists():

            print(f"MISSING: {path.name}")

            incomplete_patients.append({
                "patient": patient,
                "file": path.name,
                "reason": "Missing file"
            })

            continue

        try:
            img = nib.load(str(path))
            images[modality] = img

        except Exception as e:

            print(f"UNREADABLE: {path.name} | {e}")

            unreadable_files.append({
                "patient": patient,
                "file": path.name,
                "error": str(e)
            })

            incomplete_patients.append({
                "patient": patient,
                "file": path.name,
                "reason": "Unreadable file"
            })

    # Do not perform geometry comparison for incomplete patients
    if len(images) != 5:

        print(
            f"INCOMPLETE: {patient} "
            f"({len(images)}/5 files readable)"
        )

        continue

    reference = images["flair"]

    reference_shape = reference.shape
    reference_affine = reference.affine
    reference_spacing = reference.header.get_zooms()[:3]
    reference_orientation = nib.aff2axcodes(reference.affine)

    # Compare all five files against FLAIR
    for modality, img in images.items():

        shape_match = img.shape == reference_shape

        affine_difference = float(
            np.max(np.abs(img.affine - reference_affine))
        )

        affine_match = np.allclose(
            img.affine,
            reference_affine,
            atol=1e-5,
            rtol=0
        )

        spacing = img.header.get_zooms()[:3]

        spacing_match = np.allclose(
            spacing,
            reference_spacing,
            atol=1e-5,
            rtol=0
        )

        orientation = nib.aff2axcodes(img.affine)

        orientation_match = (
            orientation == reference_orientation
        )

        # Physical coordinates of volume corners
        corners = np.array([
            [0, 0, 0, 1],
            [reference_shape[0] - 1, 0, 0, 1],
            [0, reference_shape[1] - 1, 0, 1],
            [0, 0, reference_shape[2] - 1, 1],
            [
                reference_shape[0] - 1,
                reference_shape[1] - 1,
                reference_shape[2] - 1,
                1
            ]
        ]).T

        reference_world = reference_affine @ corners
        current_world = img.affine @ corners

        world_difference = float(
            np.max(np.abs(reference_world - current_world))
        )

        passed = (
            shape_match
            and affine_match
            and spacing_match
            and orientation_match
        )

        results.append({

            "patient": patient,
            "modality": modality,

            "shape_match": shape_match,

            "reference_shape": str(reference_shape),
            "current_shape": str(img.shape),

            "affine_match": affine_match,
            "affine_max_difference": affine_difference,

            "reference_spacing": str(reference_spacing),
            "current_spacing": str(spacing),
            "spacing_match": spacing_match,

            "reference_orientation": str(reference_orientation),
            "current_orientation": str(orientation),
            "orientation_match": orientation_match,

            "world_coordinate_max_difference": world_difference,

            "result": "PASS" if passed else "FAIL"
        })


# ============================================================
# SAVE REPORTS
# ============================================================

df = pd.DataFrame(results)

geometry_report = (
    OUTPUT_DIR / "full_geometry_validation.csv"
)

df.to_csv(geometry_report, index=False)


incomplete_df = pd.DataFrame(incomplete_patients)

incomplete_report = (
    OUTPUT_DIR / "geometry_incomplete_files.csv"
)

incomplete_df.to_csv(incomplete_report, index=False)


unreadable_df = pd.DataFrame(unreadable_files)

unreadable_report = (
    OUTPUT_DIR / "geometry_unreadable_files.csv"
)

unreadable_df.to_csv(unreadable_report, index=False)


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 70)
print("FULL DATASET GEOMETRY AUDIT SUMMARY")
print("=" * 70)

total_comparisons = len(df)

passed = (
    (df["result"] == "PASS").sum()
    if not df.empty else 0
)

failed = (
    (df["result"] == "FAIL").sum()
    if not df.empty else 0
)

print("Patients discovered:", len(PATIENTS))
print("Patients with complete readable five-file sets:",
      df["patient"].nunique())

print("Total comparisons:", total_comparisons)
print("Expected comparisons for complete dataset:", len(PATIENTS) * 5)

print("Passed:", passed)
print("Failed:", failed)

print("\nIncomplete file records:", len(incomplete_patients))
print("Unreadable file records:", len(unreadable_files))

print("\nResults by modality:")

if not df.empty:
    print(
        df.groupby("modality")["result"]
        .value_counts()
        .to_string()
    )

print("\nPatients with at least one failed geometry comparison:")

if not df.empty:
    failed_patients = sorted(
        df.loc[df["result"] == "FAIL", "patient"].unique()
    )
else:
    failed_patients = []

print(failed_patients)
print("Total failed patients:", len(failed_patients))


print("\n" + "=" * 70)
print("REPORTS SAVED")
print("=" * 70)

print(geometry_report)
print(incomplete_report)
print(unreadable_report)
