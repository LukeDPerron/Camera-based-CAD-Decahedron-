import numpy as np

from .scene_objects import Cube, Cylinder, Pyramid, SceneObject, Sphere, Transform
from .gesture_event import ShapeType


SHAPE_CLASSES = {
    ShapeType.CUBE: Cube,
    ShapeType.SPHERE: Sphere,
    ShapeType.CYLINDER: Cylinder,
    ShapeType.PYRAMID: Pyramid,
}


class ShapeFactory:
    _counts = {
        ShapeType.CUBE: 0,
        ShapeType.SPHERE: 0,
        ShapeType.CYLINDER: 0,
        ShapeType.PYRAMID: 0,
    }

    @classmethod
    def create(cls, shape_type: ShapeType, position=None) -> SceneObject:
        if not isinstance(shape_type, ShapeType):
            raise ValueError(f"Unknown shape: {shape_type}")

        transform = Transform()
        if position is not None:
            coordinates = np.asarray(position, dtype=float)
            if coordinates.shape != (3,) or not np.isfinite(coordinates).all():
                raise ValueError("Shape position must contain three finite coordinates")
            transform.position = coordinates.copy()

        cls._counts[shape_type] += 1
        shape_class = SHAPE_CLASSES[shape_type]
        return shape_class(f"{shape_class.__name__} #{cls._counts[shape_type]}", transform)
