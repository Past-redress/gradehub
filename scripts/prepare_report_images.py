from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "docs" / "screenshots"
OUT = ROOT / "docs" / "report" / "crops"
OUT.mkdir(parents=True, exist_ok=True)

# name -> (source, crop box, max width)
PLAN = {
    "admin-dashboard.png": ("02-admin-dashboard.png", (0, 0, 1440, 1060)),
    "admin-students.png": ("03-admin-students.png", None),
    "admin-offerings.png": ("06-admin-offerings.png", None),
    "admin-analytics.png": ("09-admin-analytics.png", (0, 0, 1440, 1350)),
    "teacher-dashboard.png": ("10-teacher-dashboard.png", (0, 0, 1440, 1110)),
    "teacher-grade-entry.png": ("12-teacher-grade-entry.png", None),
    "student-dashboard.png": ("13-student-dashboard.png", (0, 0, 1440, 1150)),
    "student-transcript.png": ("14-student-transcript.png", None),
    "student-analytics.png": ("15-student-analytics.png", (0, 0, 1440, 820)),
    "mobile-dashboard.png": ("16-mobile-student-dashboard.png", (0, 0, 390, 1100)),
    "mobile-sidebar.png": ("17-mobile-sidebar.png", None),
}


def main() -> None:
    for name, (source, box) in PLAN.items():
        image = Image.open(SHOTS / source).convert("RGB")
        if box is not None:
            image = image.crop(box)
        image.save(OUT / name, optimize=True)
        print(f"{name}: {image.size}")


if __name__ == "__main__":
    main()
