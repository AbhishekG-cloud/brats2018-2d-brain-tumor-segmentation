from pathlib import Path
import pandas as pd

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

OUTPUT_DIR = Path("inspection_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

HGG = {
    2, 3, 4, 5, 7, 10, 11, 12, 13, 14,
    17, 18, 19, 20, 21, 22, 23, 25, 26, 27
}

LGG = {0, 1, 6, 8, 9, 15, 16, 24, 28, 29}

local_ids = sorted({
    p.name.removesuffix("_flair.nii")
    for p in ROOT.glob("*_flair.nii")
    if p.name.startswith("Brats18_2013_")
})

rows = []

for patient in local_ids:
    number = int(patient.split("_")[2])

    if number in HGG:
        grade = "HGG"
    elif number in LGG:
        grade = "LGG"
    else:
        grade = "NOT VERIFIED"

    rows.append({
        "patient_id": patient,
        "grade": grade
    })

df = pd.DataFrame(rows)

expected_ids = HGG | LGG
local_numbers = {
    int(patient.split("_")[2])
    for patient in local_ids
}

print("=" * 55)
print("2013 GRADE MAPPING VALIDATION")
print("=" * 55)
print("Local patients:", len(local_ids))
print("HGG:", (df["grade"] == "HGG").sum())
print("LGG:", (df["grade"] == "LGG").sum())
print("Unclassified:", (df["grade"] == "NOT VERIFIED").sum())
print("Expected reference IDs:", len(expected_ids))
print("Missing reference IDs:", sorted(expected_ids - local_numbers))
print("Unexpected local IDs:", sorted(local_numbers - expected_ids))

output = OUTPUT_DIR / "2013_grade_mapping.csv"
df.to_csv(output, index=False)

print("Report saved:", output)