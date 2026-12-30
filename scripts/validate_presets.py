#!/usr/bin/env python3
"""
Strict validator for all generated Alight Motion XML presets.
Checks:
  1. Well-formed XML + XSD schema validation against schemas/scene.xsd
  2. Keyframe time monotonicity (0 <= t_0 < t_1 < ... <= 1)
  3. Property contract (either 'value' OR <kf> children, never both/empty)
  4. Verified com.alightcreative.* effect IDs
  5. Layer timing sanity (0 <= startTime < endTime <= totalTime)
"""

from __future__ import annotations
import sys
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schemas" / "scene.xsd"
PRESETS_DIR = ROOT / "presets"

VERIFIED_EFFECTS = {
    "com.alightcreative.effects.tile",
    "com.alightcreative.effects.oscillate3",
    "com.alightcreative.effects.swing2",
    "com.alightcreative.effects.shake2",
    "com.alightcreative.effects.motionblur4",
    "com.alightcreative.effects.exposure",
    "com.alightcreative.effects.brightcont2",
    "com.alightcreative.effects.satvib",
    "com.alightcreative.effects.highlightshadow",
    "com.alightcreative.effects.colorbalance",
    "com.alightcreative.effects.sharpen",
    "com.alightcreative.effects.unsharpmask",
    "com.alightcreative.effects.lightglow",
    "com.alightcreative.effects.softglow",
    "com.alightcreative.effects.darkglow",
    "com.alightcreative.glow",
    "com.alightcreative.effects.vignette",
    "com.alightcreative.effects.rgbsep",
    "com.alightcreative.effects.turbulentdisplace3",
    "com.alightcreative.effects.pinchbulge2",
    "com.alightcreative.effects.zoomblur3",
    "com.alightcreative.effects.chromaticzoomblur",
    "com.alightcreative.effects.dblur",
    "com.alightcreative.effects.stretch2",
    "com.alightcreative.effects.flicker",
    "com.alightcreative.effects.lift",
    "com.alightcreative.effects.noise",
    "com.alightcreative.effects.textprogress",
    "com.alightcreative.effects.halftonedots",
    "com.alightcreative.effects.edgeglow",
    "com.alightcreative.effects.starfield3",
    "com.alightcreative.effects.swirl4",
    "com.alightcreative.effects.wavewarp2",
    "com.alightcreative.effects.wipe2",
}


def validate_file(path: Path, schema: etree.XMLSchema) -> list[str]:
    errs: list[str] = []
    try:
        doc = etree.parse(str(path))
    except Exception as exc:
        return [f"XML parse error: {exc}"]

    if not schema.validate(doc):
        errs.append(f"XSD error: {schema.error_log.last_error}")

    root = doc.getroot()
    total_time = int(root.get("totalTime", "0"))

    for layer in root:
        if layer.tag not in ("shape", "text", "group", "color", "drawing"):
            continue
        lid = layer.get("id", "?")
        st = int(layer.get("startTime", "0"))
        et = int(layer.get("endTime", "0"))
        if not (0 <= st < et <= total_time):
            errs.append(f"Layer {lid} invalid timing: {st}..{et} (total={total_time})")

        for ef in layer.findall("effect"):
            eid = ef.get("id", "")
            if eid not in VERIFIED_EFFECTS:
                errs.append(f"Layer {lid} unverified effect id: {eid}")

        for prop in layer.iter("property"):
            has_val = prop.get("value") is not None
            kfs = prop.findall("kf")
            if has_val == bool(kfs):
                errs.append(f"Layer {lid} property '{prop.get('name')}' must have value XOR <kf>")
            prev_t = -1.0
            for kf in kfs:
                t = float(kf.get("t", "-999"))
                if not (0.0 <= t <= 1.0) or t <= prev_t:
                    errs.append(f"Layer {lid} property '{prop.get('name')}' non-monotonic kf t={t}")
                prev_t = t

        tr = layer.find("transform")
        if tr is not None:
            for ch in tr:
                kfs = ch.findall("kf")
                prev_t = -1.0
                for kf in kfs:
                    t = float(kf.get("t", "-999"))
                    if not (0.0 <= t <= 1.0) or t <= prev_t:
                        errs.append(f"Layer {lid} transform.{ch.tag} non-monotonic kf t={t}")
                    prev_t = t

    return errs


def main() -> int:
    schema = etree.XMLSchema(etree.parse(str(SCHEMA_PATH)))
    xmls = sorted(PRESETS_DIR.rglob("*.xml"))
    if not xmls:
        print("ERROR: No XML files found under presets/")
        return 1

    failed = 0
    for path in xmls:
        errs = validate_file(path, schema)
        rel = path.relative_to(ROOT)
        if errs:
            failed += 1
            print(f"FAIL  {rel}")
            for e in errs:
                print(f"      - {e}")
        else:
            print(f"PASS  {rel}")

    print(f"\nValidated {len(xmls)} XML files — {len(xmls) - failed} passed, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
