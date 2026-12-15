"""Bundle the distributable project and optionally the current recorded answers."""

from pathlib import Path
import tempfile
import zipfile

from scripts.benchmark import ROOT
from scripts.report import report


def build(root=ROOT, output=None):
    root = Path(root)
    manifest = root / "PACKAGE.txt"
    if not manifest.is_file():
        raise SystemExit(
            "Для создания копии нужна полная переносимая версия с PACKAGE.txt."
        )
    files = manifest.read_text(encoding="utf-8").splitlines()
    result = root / "runs" / "budget.jsonl"
    if not result.is_file() or result.stat().st_size == 0:
        result = root / "results" / "submission.jsonl"
    custom = result.is_file() and result.stat().st_size > 0
    destination = Path(output or (root / "CodeBench-Share.zip"))
    base = "LLM-Code-Bench/"
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        if custom:
            print("Подготовка отчёта по записанным ответам…", flush=True)
            report([result], temp / "submission.md")
        with zipfile.ZipFile(
            temp / "out.zip", "w", compression=zipfile.ZIP_DEFLATED
        ) as z:
            for name in files:
                p = root / name
                if (
                    p.is_symlink()
                    or not p.resolve().is_relative_to(root.resolve())
                    or Path(name).is_absolute()
                    or ".." in Path(name).parts
                    or Path(name).parts[0] == "runs"
                    or (p.name.startswith(".env") and name != ".env.example")
                    or p.suffix in (".sqlite", ".key", ".pem")
                    and not name.startswith("runtime/")
                ):
                    raise ValueError(f"Недопустимый путь {name}")
                if name == "DASHBOARD.html" and custom:
                    p = temp / "submission.html"
                z.write(p, base + name)
            if custom:
                z.write(result, base + "results/submission.jsonl")
                z.write(temp / "submission.md", base + "results/submission.md")
        import shutil

        shutil.copyfile(temp / "out.zip", destination)
    print("Готово.", destination)
    print(
        "Включены ответы из вашего запуска."
        if custom
        else "Включены сохранённые результаты проекта."
    )


if __name__ == "__main__":
    build()
