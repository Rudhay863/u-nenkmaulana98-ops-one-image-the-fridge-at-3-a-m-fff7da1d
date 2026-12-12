#!/usr/bin/env python3
"""The Fridge at 3 A.M. — "Beach Day Under the Bulb".

Writes one pre-rendered PNG (entry.png, shipped beside this script) to
/output/entry.png. The artwork: at 3 a.m. the fridge foods treat the
fridge light bulb as the beach sun — a pickle soaks in a soup-bowl hot
tub, an egg sunbathes on a cheese-slice towel, a ketchup bottle squeezes
"sunscreen" onto a sausage, and a broccoli stands by as the palm tree.

Stdlib only: the grader image has no Pillow, so this script validates the
PNG by hand (signature, IHDR dimensions, size cap) and copies the bytes.
"""

import argparse
import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # 1 MiB gate
MAX_DIMENSION = 1024  # 1024x1024 gate
DEFAULT_OUTPUT = "/output/entry.png"


def find_source() -> str:
    """Locate entry.png next to this script, wherever we are run from."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(script_dir, "entry.png")
    if os.path.isfile(candidate):
        return candidate
    cwd_candidate = os.path.join(os.getcwd(), "entry.png")
    if os.path.isfile(cwd_candidate):
        return cwd_candidate
    raise FileNotFoundError(
        f"entry.png not found beside main.py ({script_dir}) or in cwd"
    )


def validate_png(path: str) -> tuple[int, int, int]:
    """Check PNG signature, IHDR dimensions, and the size gate.

    Returns (width, height, byte_size). Raises ValueError on any problem.
    """
    size = os.path.getsize(path)
    if size == 0:
        raise ValueError(f"{path} is empty")
    if size > MAX_BYTES:
        raise ValueError(f"{path} is {size} bytes, over the 1 MiB gate")
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or not header.startswith(PNG_SIGNATURE):
        raise ValueError(f"{path} does not start with a PNG signature")
    # First chunk must be IHDR: length(4) + type(4) + width(4) + height(4)
    chunk_type = header[12:16]
    if chunk_type != b"IHDR":
        raise ValueError(f"{path} first chunk is {chunk_type!r}, expected IHDR")
    width, height = struct.unpack(">II", header[16:24])
    if width == 0 or height == 0:
        raise ValueError(f"{path} has zero dimension ({width}x{height})")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(
            f"{path} is {width}x{height}, over the {MAX_DIMENSION}px gate"
        )
    return width, height, size


def write_entry(output_path: str) -> tuple[int, int, int]:
    """Validate the bundled artwork and copy it to output_path."""
    source = find_source()
    width, height, size = validate_png(source)
    output_dir = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(output_dir, exist_ok=True)
    if os.path.abspath(source) != os.path.abspath(output_path):
        shutil.copyfile(source, output_path)
    # Re-validate what actually landed on disk.
    written = validate_png(output_path)
    if written != (width, height, size):
        raise ValueError(f"copied file mismatch: {written} != {(width, height, size)}")
    return width, height, size


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the fridge-at-3-a.m. entry image to /output/entry.png"
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help=f"destination path (default: {DEFAULT_OUTPUT})",
    )
    args = parser.parse_args(argv)
    try:
        width, height, size = write_entry(args.output)
    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"wrote {args.output} ({width}x{height}, {size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
