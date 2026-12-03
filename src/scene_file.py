"""Read and write editable Decahedron scenes."""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from .gesture_event import ShapeType
from .scene import Scene
from .scene_objects import Transform
from .shape_factory import SHAPE_CLASSES


def save_scene(scene: Scene, path: Path) -> None:
    objects = []
    for obj in scene.objects:
        transform = obj.transform
        objects.append({
            "name": obj.name,
            "shape": obj.shape_type.value,
            "color": list(obj.color),
            "position": transform.position.tolist(),
            "rotation": transform.rotation.tolist(),
            "scale": transform.scale.tolist(),
            "mesh_deformation": transform.mesh_deformation.tolist(),
        })
    contents = json.dumps({"version": 1, "objects": objects}, indent=2, allow_nan=False)
    stream = NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(contents + "\n")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def _transform_array(record: dict, field: str, dimensions: tuple[int, ...]) -> np.ndarray:
    values = np.asarray(record[field])
    if (values.shape != dimensions or values.dtype.kind not in "iuf"
            or not np.isfinite(values).all()):
        raise ValueError(f"Invalid {field}")
    return values.astype(float)


def load_scene(path: Path) -> Scene:
    contents = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(contents, dict) or type(contents.get("version")) is not int
            or contents["version"] != 1 or not isinstance(contents.get("objects"), list)):
        raise ValueError("Expected a Decahedron scene file with version 1.")

    scene = Scene()
    names = set()
    for index, record in enumerate(contents["objects"], start=1):
        try:
            if not isinstance(record, dict):
                raise ValueError("Expected an object record")
            name = record["name"]
            if not isinstance(name, str) or not name.strip() or name in names:
                raise ValueError("Expected a unique shape name")
            shape = ShapeType(record["shape"])
            color = record["color"]
            if (not isinstance(color, list) or len(color) != 3
                    or any(type(channel) is not int or not 0 <= channel <= 255 for channel in color)):
                raise ValueError("Expected three RGB channels between 0 and 255")
            transform = Transform(
                position=_transform_array(record, "position", (3,)),
                rotation=_transform_array(record, "rotation", (3,)),
                scale=_transform_array(record, "scale", (3,)),
                mesh_deformation=_transform_array(record, "mesh_deformation", (3, 3)),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Invalid shape {index}: {exc}") from exc
        obj = SHAPE_CLASSES[shape](name, transform)
        obj.color = tuple(color)
        names.add(name)
        scene.add(obj)
    return scene
