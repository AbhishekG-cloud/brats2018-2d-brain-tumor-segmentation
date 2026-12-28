
from pathlib import Path

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(
    r"D:\msc project\Project\brats2018-2d-brain-tumor-segmentation\HGG&LGG"
)

PATIENTS = [
    "Brats18_2013_0_1",
    "Brats18_2013_2_1",
    "Brats18_CBICA_AAB_1",
]

MODALITY = "flair"


def load_volume(patient_id, suffix):
    path = ROOT / f"{patient_id}_{suffix}.nii"

    if not path.exists():
        raise FileNotFoundError(path)

    return np.asarray(nib.load(str(path)).dataobj)


for patient_id in PATIENTS:

    flair = load_volume(patient_id, "flair")
    seg = load_volume(patient_id, "seg")

    if flair.shape != seg.shape:
        print(f"SHAPE MISMATCH: {patient_id}")
        continue

    # Select the axial slice containing the largest tumour area.
    tumour_counts = np.count_nonzero(seg, axis=(0, 1))
    slice_idx = int(np.argmax(tumour_counts))

    flair_slice = flair[:, :, slice_idx]
    seg_slice = seg[:, :, slice_idx]

    # Rotate for conventional display orientation.
    flair_slice = np.rot90(flair_slice)
    seg_slice = np.rot90(seg_slice)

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
        vmax=4
    )
    axes[2].set_title("MRI + segmentation overlay")

    for ax in axes:
        ax.axis("off")

    fig.suptitle(
        f"{patient_id} | Slice {slice_idx}",
        fontsize=13
    )

    plt.tight_layout()
    plt.show()
