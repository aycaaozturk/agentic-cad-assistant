
"""Generate parametric mounting plate designs."""

import json
from pathlib import Path


# User gives the requirements
def generate_plate_design(
    template_path: Path,
    output_path: Path,
    requirements: dict
) -> Path:  # Returns path of JSON file
    """Create a new CAD design from a plate template."""

    # Load the original template
    with template_path.open("r", encoding="utf-8") as file:
        design = json.load(file)

    # Extract requirements
    length = requirements["length"]
    width = requirements["width"]
    thickness = requirements["thickness"]
    diameter = requirements["hole_diameter"]
    hole_count = requirements["hole_count"]

    # Fixed distance of hole centers from the edges
    offset = 10.0

    # Check input requirements
    if not all(
        0 < value < float("inf")
        for value in [length, width, thickness, diameter]
    ):
        raise ValueError(
            "All dimensions must be positive and finite."
        )

    # Check supported number of holes
    if hole_count != 4:
        raise ValueError(
            f"Requested {hole_count} holes, "
            "but the current CAD template supports exactly four holes."
        )

    # Check hole diameter
    if diameter >= 2 * offset:
        raise ValueError(
            f"Requested hole diameter: {diameter} mm. "
            f"Hole diameter must be less than {2 * offset} mm "
            f"because hole centers are {offset} mm from the edges."
        )

    # Check minimum plate length
    if length <= 2 * offset + diameter:
        raise ValueError(
            f"Plate length is {length} mm. "
            f"The current template requires a length greater than "
            f"{2 * offset + diameter} mm to prevent overlapping holes."
        )

    # Check minimum plate width
    if width <= 2 * offset + diameter:
        raise ValueError(
            f"Plate width is {width} mm. "
            f"The current template requires a width greater than "
            f"{2 * offset + diameter} mm to prevent overlapping holes."
        )

    # Iterate over CAD commands
    for command in design["commands"]:

        params = command["params"]
        feature = params["feature"]

        # Update sketch
        if feature["type"] == "sketch":

            # Update dimensional parameters
            for param in params["params"]:

                if param["name"] == "d1":
                    param["expression"] = f"{width} mm"

                elif param["name"] == "d2":
                    param["expression"] = f"{length} mm"

            # Update sketch point positions
            positions = {
                "p1": [0.0, 0.0],
                "p2": [length, 0.0],
                "p3": [length, width],
                "p4": [0.0, width]
            }

            for point in feature["sketch"]["points"]:
                if point["id"] in positions:
                    point["pos"] = positions[point["id"]]

            # Update dimensional constraints
            for constraint in feature["sketch"]["constraints"]:

                if constraint.get("param") == "d1":
                    constraint["value"] = width

                elif constraint.get("param") == "d2":
                    constraint["value"] = length

        # Update extrusion
        elif feature["type"] == "extrude":

            feature["extent"]["distance"] = f"{thickness} mm"

        # Update hole
        elif feature["type"] == "hole":

            feature["diameter"] = f"{diameter} mm"

            feature["position"] = [
                offset, offset, thickness
            ]

            feature["references"][0]["edge"] = [
                0.0, width / 2, thickness
            ]

            feature["references"][1]["edge"] = [
                length / 2, 0.0, thickness
            ]

        elif feature["type"] == "pattern":

            feature["pattern"]["spacing1"] = (
              f"d2 - {2 * offset} mm"
            )

            feature["pattern"]["spacing2"] = (
              f"d1 - {2 * offset} mm"
            )

    # Save the modified design
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(design, file, indent=2)

    return output_path
