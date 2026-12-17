"""A reproducible miniature library. The two speakers are fictional."""

from pathlib import Path

from .common import encode, write_file
from .library import Library


def measure():
    k = 1.70158
    samples = [i / 1000 for i in range(1001)]
    back = [1 + (k + 1) * (t - 1) ** 3 + k * (t - 1) ** 2 for t in samples]
    cubic = [1 - (1 - t) ** 3 for t in samples]
    return {
        "samples": len(samples),
        "back": {"peak": round(max(back), 6), "at": samples[back.index(max(back))]},
        "cubic": {
            "peak": max(cubic),
            "monotone": all(a <= b for a, b in zip(cubic, cubic[1:], strict=False)),
        },
    }


def example_notes(report):
    shared = {"kind": "lesson", "basis": "visual", "scope": "The two tracks in Motion Studies."}
    yield {
        **shared,
        "id": "overshoot",
        "title": "Why did the marker pass 100%?",
        "text": "At 00:06.125, back ease-out reads 110.0% and cubic ease-out reads 92.5%. "
        "The orange marker crosses the guide, then returns to the endpoint.",
        "tags": ["overshoot", "easing"],
        "primary": "overshoot",
        "aliases": ["过冲", "回弹"],
        "evidence": [{"source": "motion", "start": 4, "end": 8, "frames": [6.125]}],
    }
    yield {
        **shared,
        "id": "timing",
        "title": "Equal durations can feel different",
        "text": "At 00:01 the orange marker has covered 52.8% of the track. The linear marker "
        "has covered 22.2%. Both arrive at the same time.",
        "tags": ["timing", "easing"],
        "primary": "timing",
        "aliases": ["缓动"],
        "evidence": [{"source": "motion", "start": 0, "end": 4, "frames": [1]}],
    }
    yield {
        **shared,
        "id": "bounded",
        "title": "Keep the indicator on its track",
        "text": "In the last scene the orange track uses cubic ease-out. Its marker stays inside "
        "the guide while the green marker travels beyond it.",
        "tags": ["easing", "progress"],
        "related": ["overshoot"],
        "relation": "compares",
        "evidence": [{"source": "motion", "start": 8, "end": 12, "frames": [10]}],
    }
    yield {
        "id": "context",
        "kind": "lesson",
        "basis": "caption",
        "title": "When is extra travel useful?",
        "text": "Inez welcomes extra motion in a decorative marker and rules it out for a "
        "progress indicator. The purpose of the component changes the recommendation.",
        "scope": "A design critique available only as timed text.",
        "tags": ["progress", "overshoot"],
        "related": ["overshoot"],
        "relation": "qualifies",
        "evidence": [
            {"source": "critique", "start": 0, "end": 4.6},
            {"source": "critique", "start": 4.6, "end": 9.8},
        ],
    }
    test = {
        "scope": "A simulated progress indicator with a hard upper bound.",
        "environment": "Python, normalized time in [0, 1], 1,001 samples.",
        "expected": "No sample should exceed 1.0.",
        "limits": "A discrete numerical test cannot establish how an animation feels.",
        "tags": ["overshoot", "progress"],
    }
    yield {
        **test,
        "id": "back-test",
        "kind": "failure",
        "title": "Back easing breaks the limit",
        "text": f"The peak is {report['back']['peak']:.4f} at t = {report['back']['at']:.3f}.",
        "steps": ["Set k = 1.70158.", "Sample 1 + (k+1)(t-1)³ + k(t-1)² every 0.001."],
        "related": ["overshoot", "context"],
        "relation": "supports",
        "result": "failed",
        "evidence": [{"source": "measurements", "locator": "back.peak"}],
    }
    yield {
        **test,
        "id": "cubic-test",
        "kind": "experiment",
        "title": "Cubic easing passes the retest",
        "text": f"The maximum is {report['cubic']['peak']:.1f}. No sampled position moves backward.",
        "steps": ["Keep the same sample times.", "Evaluate 1 − (1 − t)³ at each point."],
        "related": ["back-test", "bounded"],
        "relation": "retests",
        "result": "passed",
        "evidence": [{"source": "measurements", "locator": "cubic.peak and cubic.monotone"}],
    }


def populate(root):
    """Use only the demonstration's own inputs. A rerun must never overwrite user material."""
    lib = Library(root)
    files = lib.root / "inputs"
    package = Path(__file__).parent / "sample"
    for name in ("motion.mp4", "motion.vtt", "critique.vtt"):
        write_file(files / name, (package / name).read_bytes())
    report = measure()
    write_file(files / "measurements.json", encode(report))
    lib.ingest(
        files / "motion.mp4",
        sid="motion",
        title="Motion Studies",
        by="Mira Chen",
        series="Design lab",
        tags=["animation"],
        sidecar=files / "motion.vtt",
        duration=12,
    )
    lib.ingest(
        files / "critique.vtt",
        sid="critique",
        title="Design critique",
        by="Inez Ruiz",
        series="Design lab",
        tags=["interaction"],
    )
    lib.ingest(
        files / "measurements.json",
        sid="measurements",
        title="Curve measurements",
        by="Lab",
        version="1.0",
        tags=["measurement"],
    )
    for note in example_notes(report):
        lib.add(note)
    return lib
