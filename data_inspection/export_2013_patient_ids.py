from pathlib import Path

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

OUTPUT_DIR = Path("inspection_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

patient_ids = sorted({
    p.name.removesuffix("_flair.nii")
    for p in ROOT.glob("*_flair.nii")
})

patients_2013 = [
    patient for patient in patient_ids
    if patient.startswith("Brats18_2013_")
]

output = OUTPUT_DIR / "2013_patient_ids.txt"
output.write_text("\n".join(patients_2013), encoding="utf-8")

print("2013 patients:", len(patients_2013))
print("\n".join(patients_2013))
print("\nSaved:", output)