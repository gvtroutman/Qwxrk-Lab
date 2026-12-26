"""A synthetic brightness dip, rounded to the nearest ppm with ties upward."""
from qwxrk import Plugin


def depth(inputs):
    base, low = inputs.get("baseline"), inputs.get("minimum")
    if (set(inputs) != {"baseline", "minimum"} or type(base) is not int
            or type(low) is not int or not 1 <= base <= 10**12 or not 0 <= low <= base):
        raise ValueError("Use integer counts with 0 <= minimum <= baseline and baseline in 1..10^12.")
    return {"depth_ppm": (2_000_000 * (base - low) + base) // (2 * base)}


def register(registry):
    registry.register(Plugin(
        "eclipse@1", "Divide lost counts by baseline, rounding to nearest ppm with ties upward.",
        "Python standard library. Two integer counts up to 10^12.",
        dict(question="How deep is the dip relative to baseline?",
             hypothesis="The decrease exceeds 2000 ppm.", credit="qwxrk lab contributors",
             sources="Synthetic photon counts, MIT.", notes="Two counts cannot establish a cause.",
             inputs={"baseline": 40000, "minimum": 39900}), depth))
