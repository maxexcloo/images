"""Build active image recipes using pinned upstream contexts."""

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RELEASE = re.compile(r"v?\d+\.\d+\.\d+(?:[-+].*)?")


def images():
    return sorted(path.parent.name for path in ROOT.glob("*/source.json"))


def source(name):
    data = json.loads((ROOT / name / "source.json").read_text())
    data.setdefault("architectures", ["amd64", "arm64"])
    upstream = f"https://github.com/{data['repository']}.git"
    if git_query := data.pop("gitQuery", None):
        data["context"] = f"{upstream}?ref={data['revision']}&{git_query}"
    else:
        data["context"] = f"{upstream}#{data['revision']}"
    return data


def matrix(image="all", changed_files=None):
    catalogue = {name: dict(image=name, **source(name)) for name in images()}
    for recipe in catalogue.values():
        recipe["version"] = (
            recipe["reference"] if RELEASE.fullmatch(recipe["reference"]) else ""
        )
    selected = set(catalogue) if image == "all" else {image}
    if changed_files is not None:
        selected &= {path.partition("/")[0] for path in changed_files}
    recipes = [catalogue[name] for name in sorted(selected)]
    return {
        "required": bool(recipes),
        "include": recipes,
        "build": [
            {"architecture": architecture, "recipe": recipe}
            for recipe in recipes
            for architecture in recipe["architectures"]
        ],
    }


def changes_since(revision):
    if not revision:
        return None
    # A baseline lost to rewritten history cannot limit the rebuild.
    if (
        subprocess.run(
            ["git", "cat-file", "-e", f"{revision}^{{commit}}"],
            capture_output=True,
            check=False,
            cwd=ROOT,
        ).returncode
        != 0
    ):
        return None
    # A delayed run must not overwrite a newer successful publication.
    if (
        subprocess.run(
            ["git", "merge-base", "--is-ancestor", "HEAD", revision],
            check=False,
            cwd=ROOT,
        ).returncode
        == 0
    ):
        return []
    return subprocess.check_output(
        ["git", "diff", "--name-only", "--no-renames", "-z", revision, "HEAD"],
        cwd=ROOT,
        text=True,
    ).split("\0")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "matrix"])
    parser.add_argument("image", default="all", nargs="?")
    parser.add_argument("--changed-from")
    args = parser.parse_args()
    if args.action == "matrix":
        changed_files = changes_since(args.changed_from)
        print(json.dumps(matrix(args.image, changed_files)))
        return
    selected = images() if args.image == "all" else [args.image]
    platform = subprocess.check_output(
        ["docker", "info", "--format", "{{.OSType}}/{{.Architecture}}"], text=True
    ).strip()
    platform = platform.replace("/aarch64", "/arm64").replace("/x86_64", "/amd64")
    for name in selected:
        data = source(name)
        if platform.split("/")[1] not in data["architectures"]:
            if args.image == "all":
                print(
                    f"Skipping {name}: {platform} is outside its configured architectures."
                )
                continue
            raise ValueError(f"{name} does not support {platform}")
        subprocess.run(
            [
                "docker",
                "buildx",
                "build",
                "--build-arg",
                f"UPSTREAM_REFERENCE={data['reference']}",
                "--build-context",
                f"upstream={data['context']}",
                "--load",
                "--platform",
                platform,
                "--tag",
                f"images-{name}:test",
                name,
            ],
            check=True,
            cwd=ROOT,
        )


if __name__ == "__main__":
    main()
