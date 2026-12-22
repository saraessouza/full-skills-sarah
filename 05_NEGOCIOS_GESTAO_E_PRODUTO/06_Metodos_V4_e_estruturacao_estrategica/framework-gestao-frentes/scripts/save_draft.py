#!/usr/bin/env python3
"""Save a validated, non-final briefing without producing Finish artifacts."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import secrets
import sys
import unicodedata

from validate_front_config import validate


def safe_slug(front):
    value = front.get("slug") or front.get("name") or ""
    ascii_value = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", ascii_value.lower()).strip("-")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)

    try:
        config = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"valid": False, "errors": [{"path": "$", "message": str(exc)}]}, ensure_ascii=False))
        return 1

    draft_validation = validate(config, "draft")
    if not draft_validation["valid"]:
        print(json.dumps(draft_validation, ensure_ascii=False))
        return 1

    slug = safe_slug(config.get("front", {}))
    if not slug:
        print(json.dumps({"valid": False, "errors": [{"path": "front.slug", "message": "Slug vazio"}]}, ensure_ascii=False))
        return 1

    finish_validation = validate(config, "finish")
    completed_stages = list(config.get("wizard", {}).get("confirmed_steps", []))
    saved = dict(config)
    saved.update({
        "saved_at": datetime.now(timezone.utc).isoformat(),
        "completed_stages": completed_stages,
        "validation": {"draft": draft_validation, "finish": finish_validation},
    })
    target = args.output_dir / f"briefing-{slug}.json"
    directory_fd = None
    temporary_name = None
    temporary_path = None
    try:
        payload = json.dumps(saved, ensure_ascii=False, indent=2) + "\n"
        if args.output_dir.is_symlink():
            raise OSError("Diretório de rascunhos não pode ser symlink")
        args.output_dir.mkdir(parents=True, exist_ok=True)
        temporary_name = f".briefing-{secrets.token_hex(8)}.tmp"
        if os.name == "nt":
            temporary_path = args.output_dir / temporary_name
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
            temporary_fd = os.open(temporary_path, flags, 0o600)
        else:
            directory_fd = os.open(args.output_dir, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
            temporary_fd = os.open(temporary_name, flags, 0o600, dir_fd=directory_fd)
        with os.fdopen(temporary_fd, "w", encoding="utf-8") as output:
            output.write(payload)
            output.flush()
            os.fsync(output.fileno())
        if args.overwrite:
            if os.name == "nt":
                if target.is_symlink():
                    target.unlink()
                os.replace(temporary_path, target)
            else:
                os.replace(temporary_name, target.name,
                           src_dir_fd=directory_fd, dst_dir_fd=directory_fd)
        else:
            if os.name == "nt":
                os.link(temporary_path, target)
            else:
                os.link(temporary_name, target.name,
                        src_dir_fd=directory_fd, dst_dir_fd=directory_fd,
                        follow_symlinks=False)
    except (OSError, TypeError, ValueError) as exc:
        print(json.dumps({"error": str(exc), "path": str(target)}, ensure_ascii=False))
        return 1
    finally:
        if temporary_path is not None:
            try:
                temporary_path.unlink()
            except FileNotFoundError:
                pass
        elif temporary_name is not None and directory_fd is not None:
            try:
                os.unlink(temporary_name, dir_fd=directory_fd)
            except FileNotFoundError:
                pass
        if directory_fd is not None:
            os.close(directory_fd)

    print(json.dumps({
        "path": str(target),
        "completed_stages": completed_stages,
        "finish_errors": finish_validation["errors"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
