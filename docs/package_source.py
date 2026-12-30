from pathlib import Path
import zipfile

root = Path(r"D:\DsH\Java Web\gradehub")
out = Path(r"D:\DsH\Java Web\提交材料\GradeHub-大学成绩管理系统-源代码与SQL.zip")
out.parent.mkdir(parents=True, exist_ok=True)

excluded_dirs = {".git", "target", "node_modules", "dist", "docs", "__pycache__"}
files = []
for path in root.rglob("*"):
    if not path.is_file():
        continue
    rel = path.relative_to(root)
    if any(part in excluded_dirs for part in rel.parts):
        continue
    if path.suffix == ".pyc" or path.name == ".env":
        continue
    files.append((path, rel))

files.sort(key=lambda item: item[1].parts)
with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for path, rel in files:
        zf.write(path, arcname=str(Path(root.name) / rel))

print(f"{out}")
print(f"files={len(files)} bytes={out.stat().st_size} mb={out.stat().st_size / 1024 / 1024:.3f}")
