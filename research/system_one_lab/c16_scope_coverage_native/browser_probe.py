"""Optional real browser readback of the actual evidence page; private temporary file fixture, no web server."""
import argparse
import json
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory

from replay import FROZEN, ROOT, evaluate, load


class Summary(HTMLParser):
    def __init__(self):
        super().__init__()
        self.shown = None
        self.active = False
        self.text = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "details" and attrs.get("id") == "scope-eval-details":
            self.shown = "hidden" not in attrs
        if tag == "p" and attrs.get("id") == "scope-eval-summary":
            self.active = True

    def handle_endtag(self, tag):
        if tag == "p":
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.text += data


def main(chrome):
    native = load("native_models", ROOT / "scripts/build_site_data.py")
    dev = load("controlled_public_witness", FROZEN / "report.py")
    result = evaluate.evaluate_scope(dev.LocalAvailabilityDouble())
    data = json.loads((ROOT / "site/data.json").read_text())
    # Every other field remains the archived site input. Inject the current site builder's native result, not handwritten strings.
    groups = native.scope_model_facts(result)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in ("site.css", "site.js"):
            shutil.copyfile(ROOT / "site" / name, root / name)
        for case in ("archived", "partial"):
            if case == "partial":
                data["models"]["decision"].update(groups)
            # In-memory fetch seam for file://; the tested page JS and its bind/boot path are unchanged.
            stub = '<meta http-equiv="Content-Security-Policy" content="connect-src \'none\'">' + (
                '<script>const localData=' + json.dumps(data).replace("<", "\\u003c") +
                ';window.fetch=async function(u){if(u!=="data.json")throw Error("offline");return {json:async()=>localData};};</script>')
            html = (ROOT / "site/evidence.html").read_text().replace("<head>", "<head>" + stub, 1)
            path = root / "evidence.html"; path.write_text(html)
            proc = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--disable-background-networking",
                       "--disable-component-update", "--disable-sync", "--disable-extensions", "--no-first-run",
                       "--no-default-browser-check", "--no-proxy-server", "--host-resolver-rules=MAP * ~NOTFOUND",
                       "--user-data-dir=" + str(root / "test-profile"), "--dump-dom", path.as_uri()],
                      capture_output=True, text=True, timeout=40)
            if proc.returncode:
                raise RuntimeError(f"headless browser exited {proc.returncode}")
            p = Summary(); p.feed(proc.stdout)
            expected = groups["scope_readback"]["text"] if case == "partial" else ""
            if p.shown is not (case == "partial") or p.text != expected:
                raise AssertionError(f"{case}: report visibility/text differs from checked consumer")
            print(case + ": " + ("visible; exact CLI-equivalent disclosure available" if p.shown else "legacy card unchanged; optional detail hidden"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--chrome", required=True, help="path to a local Chromium-compatible browser executable")
    main(ap.parse_args().chrome)
