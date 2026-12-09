#!/usr/bin/env python3
"""Validate and package the PortalGun Bedrock compatibility assets."""

import json
from pathlib import Path, PurePosixPath
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "pack"
MAPPING = ROOT / "custom_mappings" / "geyser_item_mappings.json"
DIST = ROOT / "dist"
VANILLA_GLINT = "textures/misc/enchanted_item_glint"


class BuildError(ValueError):
    pass


def require(condition, source, message):
    if not condition:
        raise BuildError(f"{source}: {message}")


def invalid_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def read_json(path):
    try:
        data = json.loads(path.read_bytes(), parse_constant=invalid_constant)
    except (OSError, ValueError) as error:
        raise BuildError(f"{path.relative_to(ROOT)}: {error}") from error
    return data


def texture_exists(reference, files):
    if not isinstance(reference, str):
        return False
    path = PurePosixPath(reference)
    if path.suffix in {".png", ".tga", ".jpg"}:
        return reference in files
    return any(f"{reference}{suffix}" in files for suffix in (".png", ".tga", ".jpg"))


def validate_pack(documents, files):
    geometry = set()
    animations = set()
    attachables = {}
    for name, data in documents.items():
        source = f"pack/{name}"
        try:
            if name.startswith("models/"):
                geometry.update(model["description"]["identifier"] for model in data["minecraft:geometry"])
            elif name.startswith("animations/"):
                animations.update(data["animations"].keys())
            elif name.startswith("attachables/"):
                description = data["minecraft:attachable"]["description"]
                identifier = description["identifier"]
                require(identifier not in attachables, source, f"duplicate attachable {identifier!r}")
                attachables[identifier] = (source, description)
        except (KeyError, TypeError, AttributeError) as error:
            raise BuildError(f"{source}: invalid resource definition ({error})") from error

    for source, description in attachables.values():
        try:
            for field, definitions in (("geometry", geometry), ("animations", animations)):
                references = description[field]
                require(references, source, f"no {field} references")
                for alias, reference in references.items():
                    require(reference in definitions, source, f"{field}.{alias} references missing {reference!r}")
            textures = description["textures"]
            require("default" in textures, source, "missing textures.default")
            for alias, reference in textures.items():
                if alias == "enchanted" and reference == VANILLA_GLINT:
                    continue
                require(texture_exists(reference, files), source, f"textures.{alias} references missing texture {reference!r}")
        except (KeyError, TypeError, AttributeError) as error:
            raise BuildError(f"{source}: invalid attachable definition ({error})") from error
    return attachables


def validate_mapping(mapping, attachables, documents, files):
    source = MAPPING.relative_to(ROOT)
    atlas = "textures/item_texture.json"
    require(atlas in documents, source, f"missing pack/{atlas}")
    atlas_data = documents[atlas]
    require(isinstance(atlas_data, dict), f"pack/{atlas}", "expected a JSON object")
    try:
        icons = atlas_data["texture_data"]
        require(isinstance(icons, dict), f"pack/{atlas}", "expected a texture_data object")
    except KeyError as error:
        raise BuildError(f"pack/{atlas}: missing texture_data") from error

    require(isinstance(mapping, dict), source, "expected a JSON object")
    require(mapping.get("format_version") == 2, source, "expected format_version 2")
    items = mapping.get("items")
    require(isinstance(items, dict) and items, source, "expected a nonempty items object")
    for java_item, entries in items.items():
        require(isinstance(entries, list) and entries, source, f"{java_item}: expected a nonempty mapping list")
        for index, entry in enumerate(entries):
            location = f"{source} ({java_item}[{index}])"
            try:
                identifier = entry["bedrock_identifier"]
                require(identifier in attachables, location, f"missing attachable {identifier!r}")
                options = entry["bedrock_options"]
                require("dyeable" not in options, location, "remove bedrock_options.dyeable")
                icon = options["icons"]["default"]
                expected = f"{identifier.replace(':item/', '.item_')}_icon"
                require(icon == expected, location, f"icon {icon!r} should be {expected!r} for {identifier!r}")
                require(icon in icons, location, f"missing icon {icon!r} in pack/{atlas}")
                icon_entry = icons[icon]
                require(isinstance(icon_entry, dict), f"pack/{atlas}", f"invalid entry for icon {icon!r}")
                reference = icon_entry.get("textures")
                require(texture_exists(reference, files), f"pack/{atlas}", f"icon {icon!r} references missing texture {reference!r}")
                expected_path = f"textures/item/{identifier.split('/')[-1]}_icon"
                require(reference == expected_path or PurePosixPath(reference).with_suffix("").as_posix() == expected_path,
                        f"pack/{atlas}", f"icon {icon!r} uses {reference!r}, expected {expected_path!r}")
            except (KeyError, TypeError, AttributeError) as error:
                raise BuildError(f"{location}: invalid mapping ({error})") from error


def build():
    files = {
        path.relative_to(PACK).as_posix(): path
        for path in sorted(PACK.rglob("*"))
        if path.is_file() and not any(part.startswith(".") for part in path.relative_to(PACK).parts)
    }
    require("manifest.json" in files, "pack/manifest.json", "missing pack manifest")
    documents = {name: read_json(path) for name, path in files.items() if path.suffix == ".json"}
    manifest_source = "pack/manifest.json"
    try:
        manifest = documents["manifest.json"]
        version = manifest["header"]["version"]
        modules = manifest["modules"]
        require(isinstance(version, list) and len(version) == 3
                and all(type(part) is int and part >= 0 for part in version),
                manifest_source, "expected three nonnegative integers for header.version")
        require(modules and all(module["version"] == version for module in modules),
                manifest_source, "module versions must match header.version")
    except (KeyError, TypeError) as error:
        raise BuildError(f"{manifest_source}: invalid manifest ({error})") from error
    attachables = validate_pack(documents, files)
    validate_mapping(read_json(MAPPING), attachables, documents, files)

    DIST.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=DIST) as temporary:
        zip_path = Path(temporary) / "portalgun.zip"
        mapping_path = Path(temporary) / MAPPING.name
        with ZipFile(zip_path, "w") as archive:
            for name, path in files.items():
                archive.writestr(ZipInfo(name), path.read_bytes(), compress_type=ZIP_DEFLATED)
        mapping_path.write_bytes(MAPPING.read_bytes())
        zip_path.replace(DIST / zip_path.name)
        mapping_path.replace(DIST / mapping_path.name)
    print("Built dist/portalgun.zip and dist/geyser_item_mappings.json")


if __name__ == "__main__":
    try:
        build()
    except (BuildError, OSError) as error:
        sys.exit(f"Build failed: {error}")
