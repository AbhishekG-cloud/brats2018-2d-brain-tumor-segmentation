
from pathlib import Path
from collections import defaultdict, Counter

# ==================================================
# 1. DATASET ROOT
# ==================================================

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

EXPECTED_MODALITIES = {
    "flair",
    "t1",
    "t1ce",
    "t2",
    "seg"
}

# ==================================================
# 2. VALIDATE DATASET DIRECTORY
# ==================================================

print("=" * 65)
print("DATASET DIRECTORY INSPECTION")
print("=" * 65)

print(f"Dataset root: {ROOT}")

if not ROOT.exists():
    raise FileNotFoundError(
        f"\nDataset directory not found:\n{ROOT}"
    )

if not ROOT.is_dir():
    raise NotADirectoryError(
        f"\nSpecified dataset path is not a directory:\n{ROOT}"
    )

# ==================================================
# 3. DISCOVER NIFTI FILES
# ==================================================

nifti_files = (
    list(ROOT.rglob("*.nii")) +
    list(ROOT.rglob("*.nii.gz"))
)

print(f"Total NIfTI files: {len(nifti_files)}")

if not nifti_files:
    raise RuntimeError(
        "\nNo NIfTI files found. Check the dataset directory structure."
    )

# ==================================================
# 4. GROUP FILES BY PATIENT
# ==================================================

patients = defaultdict(list)
unexpected_files = []

for file in nifti_files:

    filename = file.name

    if filename.endswith(".nii.gz"):
        stem = filename[:-7]

    elif filename.endswith(".nii"):
        stem = filename[:-4]

    else:
        continue

    parts = stem.rsplit("_", 1)

    if len(parts) != 2:
        unexpected_files.append(str(file))
        continue

    patient_id, modality = parts

    modality = modality.lower()

    if modality not in EXPECTED_MODALITIES:
        unexpected_files.append(str(file))
        continue

    patients[patient_id].append(modality)

# ==================================================
# 5. PATIENT COMPLETENESS
# ==================================================

complete_patients = []
incomplete_patients = []

missing_by_modality = Counter()
duplicate_by_modality = Counter()

for patient_id, modalities in sorted(patients.items()):

    modality_counts = Counter(modalities)

    missing = EXPECTED_MODALITIES - set(modalities)

    duplicates = {
        modality: count
        for modality, count in modality_counts.items()
        if count > 1
    }

    if not missing and not duplicates:
        complete_patients.append(patient_id)

    else:
        incomplete_patients.append(patient_id)

    for modality in missing:
        missing_by_modality[modality] += 1

    for modality in duplicates:
        duplicate_by_modality[modality] += 1

# ==================================================
# 6. DIRECTORY SUMMARY
# ==================================================

print("\n" + "=" * 65)
print("PATIENT SUMMARY")
print("=" * 65)

print(f"Total unique patients : {len(patients)}")
print(f"Complete patients     : {len(complete_patients)}")
print(f"Incomplete patients   : {len(incomplete_patients)}")

# ==================================================
# 7. MODALITY COUNTS
# ==================================================

print("\n" + "=" * 65)
print("MODALITY COUNTS")
print("=" * 65)

modality_counts = Counter()

for modalities in patients.values():
    modality_counts.update(modalities)

for modality in sorted(EXPECTED_MODALITIES):

    print(
        f"{modality.upper():10}: "
        f"{modality_counts[modality]}"
    )

# ==================================================
# 8. MISSING MODALITIES
# ==================================================

print("\n" + "=" * 65)
print("MISSING MODALITIES SUMMARY")
print("=" * 65)

for modality in sorted(EXPECTED_MODALITIES):

    print(
        f"{modality.upper():10}: "
        f"{missing_by_modality[modality]} patients"
    )

# ==================================================
# 9. INCOMPLETE PATIENTS
# ==================================================

print("\n" + "=" * 65)
print("INCOMPLETE PATIENT DETAILS")
print("=" * 65)

if not incomplete_patients:

    print("No incomplete patients found.")

else:

    for patient_id in incomplete_patients:

        modalities = Counter(patients[patient_id])

        missing = EXPECTED_MODALITIES - set(modalities)

        duplicates = {
            modality: count
            for modality, count in modalities.items()
            if count > 1
        }

        print(f"\nPatient: {patient_id}")

        if missing:
            print("Missing modalities:", sorted(missing))

        if duplicates:
            print("Duplicate modalities:", duplicates)

# ==================================================
# 10. UNEXPECTED FILES
# ==================================================

print("\n" + "=" * 65)
print("UNEXPECTED FILES")
print("=" * 65)

if not unexpected_files:
    print("No unexpected files found.")

else:

    for filename in unexpected_files:
        print(filename)

print(f"\nTotal unexpected files: {len(unexpected_files)}")

# ==================================================
# 11. FINAL DATASET INTEGRITY REPORT
# ==================================================

print("\n" + "=" * 65)
print("FINAL DATASET INTEGRITY REPORT")
print("=" * 65)

total_patients = len(patients)

if total_patients > 0:

    complete_percentage = (
        len(complete_patients) / total_patients
    ) * 100

    print(f"Complete patient percentage: {complete_percentage:.2f}%")

print(f"Total patients             : {total_patients}")
print(f"Total NIfTI files          : {len(nifti_files)}")
print(f"Complete patients          : {len(complete_patients)}")
print(f"Incomplete patients        : {len(incomplete_patients)}")
print(f"Unexpected files           : {len(unexpected_files)}")

print("\n" + "=" * 65)
print("INSPECTION COMPLETE")
print("=" * 65)
