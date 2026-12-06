"""Validate and atomically write the make.fun single-line competition entry to entry.txt."""

import os
import sys
import tempfile

LINE = "By 2027, the model that writes my code will review its own pull requests and approve them before I finish reading the diff."


def main() -> int:
    if not (1 <= len(LINE) <= 140) or "\n" in LINE or "\r" in LINE:
        print(
            "Validation failed: LINE must be a single line of 1 to 140 characters without newlines or carriage returns.",
            file=sys.stderr,
        )
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    target_path = os.path.join(output_dir, "entry.txt")
    tmp_path = None

    try:
        os.makedirs(output_dir, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=output_dir,
            prefix=".entry.",
            suffix=".tmp",
            delete=False,
        ) as tmp_file:
            tmp_path = tmp_file.name
            tmp_file.write(LINE)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
        os.replace(tmp_path, target_path)
    except OSError as exc:
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
        print(f"Error writing {target_path}: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
