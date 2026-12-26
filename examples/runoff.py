"""Ideal collection from a rectangular catchment with no losses."""
from qwxrk import Plugin


def volume(inputs):
    if (set(inputs) != {"area_cm2", "rain_mm"}
            or any(type(v) is not int or not 0 <= v <= 1_000_000 for v in inputs.values())
            or not inputs["area_cm2"]):
        raise ValueError("Supply positive area and nonnegative rainfall as integers up to 1,000,000.")
    return {"volume_ml": inputs["area_cm2"] * inputs["rain_mm"] / 10}


def register(registry):
    registry.register(Plugin(
        "runoff@1", "Multiply area in square centimeters by rain depth in millimeters and divide by ten.",
        "Python standard library. Integer measurements up to 1,000,000.",
        dict(question="How much water falls on the catchment?",
             hypothesis="The ideal collected volume exceeds 500 mL.", credit="qwxrk lab contributors",
             sources="Synthetic catchment, MIT.", notes="Uniform rain with no evaporation or overflow.",
             inputs={"area_cm2": 500, "rain_mm": 15}), volume))
