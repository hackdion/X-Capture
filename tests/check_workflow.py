"""Validate the saved source actions and their rebuilt equivalents."""
import plistlib
import re
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / "src/X Capture v1.6.workflow.plist"
built = ROOT / "dist/X Capture v1.6 unsigned.shortcut"
guid = re.compile(r"^[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$")

def normalize(value, ids):
    if isinstance(value, dict):
        return {k: normalize(v, ids) for k, v in sorted(value.items())}
    if isinstance(value, list):
        return [normalize(v, ids) for v in value]
    if isinstance(value, str) and guid.fullmatch(value):
        return ids.setdefault(value, f"uuid-{len(ids)}")
    return value

a = plistlib.loads(source.read_bytes())
assert a["WFWorkflowName"] == "X Capture v1.6"
actions = a["WFWorkflowActions"]
names = {x["WFWorkflowActionIdentifier"].rsplit(".", 1)[-1] for x in actions}
assert {"previewdocument", "documentpicker.save", "setclipboard", "openurl", "base64encode"}.issubset({
    x["WFWorkflowActionIdentifier"].removeprefix("is.workflow.actions.") for x in actions
})
assert built.is_file(), "Run python3 src/build.py first"
b = plistlib.loads(built.read_bytes())
assert normalize(a, {}) == normalize(b, {}), "Rebuilt workflow differs from tested source"
bundle = ROOT / "releases/X Capture v1.6.shortcut"
assert hashlib.sha256(bundle.read_bytes()).hexdigest() == "a2f5aaacd65017d766325cea9a96109c8bd94c3f5d76a312aa3be2c7e99a8589"
print(f"PASS: {len(actions)} actions, rebuilt workflow agrees with saved source, signed artifact SHA-256 matches")
