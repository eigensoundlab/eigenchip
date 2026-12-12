// SPDX-License-Identifier: Apache-2.0
// Copyright 2026 Daniel Sandner
//
// The engine room: Python (Pyodide) in a worker, running the eigenchip package
// unchanged. The page sends one message per action; nothing leaves the browser.
// This is a module worker (see app.js): current Pyodide refuses classic ones.

const PYODIDE_VERSION = "314.0.7";
const query = new URL(self.location.href).searchParams;
// ?pyodide=/some/path/ serves Pyodide from elsewhere (a local copy, another mirror)
const INDEX = new URL(query.get("pyodide") || `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`, self.location.href).href;
const ROOT = new URL("../", self.location.href).href;      // the repository root, as served

let pyodide = null;
let call = null;
let numpy = false;

const say = (text) => postMessage({ type: "status", text });

const BOOT = `
import json, sys
sys.path.insert(0, "/app")
import eigenchip
from eigenchip.app import Session, to_json
import clio_synth
import os, shutil
from eigenchip import soundtrack as _soundtrack

session = Session()
ROOTS = {"st": "/st", "game": "/game"}                  # a soundtrack being worked on, and a game being looked at
desk = {"st": None}

def _inside(root, path):
    parts = [p for p in str(path).split("/") if p]
    if not parts or any(p in (".", "..") for p in parts):
        raise ValueError("That is not a file of the folder: " + str(path))
    return os.path.join(ROOTS[root], *parts)

def _st():
    if desk["st"] is None:
        raise ValueError("Open a soundtrack or begin one first.")
    return desk["st"]

def _stview():
    _st().write_pool()                                  # music.json is always the pool of what is chosen
    return to_json(_st().view())

def _soundtrack_call(name, a, blob):
    if name == "st_clear":
        shutil.rmtree(ROOTS[a["root"]], ignore_errors=True)
        os.makedirs(ROOTS[a["root"]])
        if a["root"] == "st":
            desk["st"] = None
        return to_json(True)
    if name == "st_put":
        path = _inside(a["root"], a["path"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(_bytes(blob))
        return to_json(True)
    if name == "st_file":
        with open(_inside(a["root"], a["path"]), "rb") as f:
            return f.read()
    if name == "st_new":
        shutil.rmtree(ROOTS["st"], ignore_errors=True)
        desk["st"] = _soundtrack.Soundtrack(ROOTS["st"], create=True, title=a.get("title") or "Soundtrack")
        return _stview()
    if name == "st_load":
        desk["st"] = None
        if not os.path.isfile(os.path.join(ROOTS["st"], _soundtrack.INDEX)):
            raise ValueError("That folder is not a soundtrack: it has no soundtrack.json.")
        desk["st"] = _soundtrack.Soundtrack(ROOTS["st"])
        return to_json(_st().view())
    if name == "st_keep":
        _st().keep(session, a["name"], a.get("version") or None, a.get("title") or None, clio_synth,
                   a.get("mute") or (), a.get("key") or None, **(a.get("settings") or {}))
        return _stview()
    if name == "st_again":
        _st().again(a["name"], synth=clio_synth)
        return _stview()
    if name == "st_choose":
        _st().choose(a["name"], a["version"])
        return _stview()
    if name == "st_remove":
        _st().remove(a["name"], a.get("version") or None)
        return _stview()
    if name == "st_zip":
        return _st().archive()
    if name == "st_uses":
        return to_json(_soundtrack.uses(ROOTS["game"]))
    if name == "st_into":
        _path, added, replaced, kept = _st().write_pool(ROOTS["game"], bool(a.get("replace")))
        return to_json({"added": added, "replaced": replaced, "kept": kept})
    raise ValueError("unknown command " + name)

def _progress(fraction, text):
    js_progress(float(fraction), str(text))

def _bytes(blob):
    return bytes(blob.to_py()) if blob is not None else None

def _call(name, payload, blob):
    a = json.loads(payload)
    if name.startswith("st_"):
        return _soundtrack_call(name, a, blob)
    if name == "open_midi":
        return to_json(session.open_midi(_bytes(blob), a.get("title", ""), a.get("truth")))
    if name == "open_audio":
        import numpy as np
        samples = np.frombuffer(_bytes(blob), dtype=np.float32)
        return to_json(session.open_audio(samples, a.get("rate", 22050), a.get("title", ""),
                                          progress=_progress, **a.get("options", {})))
    if name == "open_midi_as_audio":
        return to_json(session.open_midi_as_audio(_bytes(blob), a.get("title", ""), a.get("colour", "band"),
                                                  a.get("drums", True), a.get("truth"),
                                                  progress=_progress, **a.get("options", {})))
    if name == "open_tune":
        return to_json(session.open_tune(a.get("text", ""), a.get("tempo", 100), tuple(a.get("meter", [4, 4])),
                                         a.get("title", "A tune"), a.get("notes"), a.get("sections")))
    if name == "open_hum":
        import numpy as np
        samples = np.frombuffer(_bytes(blob), dtype=np.float32)
        return to_json(session.open_hum(samples, a.get("rate", 22050), a.get("tempo", 100),
                                        tuple(a.get("meter", [4, 4])), a.get("title", "A hummed tune"), _progress,
                                        a.get("grid", 0.25)))
    if name == "arrange":
        return to_json(session.arrange(a.get("arranger", "roles-arp"), a.get("voices", 3), a.get("steps_per_beat", 4),
                                       expression=a.get("expression", "full"), style=a.get("style", "plain"),
                                       chords=a.get("chords"), form=a.get("form"), ending=a.get("ending", False),
                                       key=a.get("key"), lead=a.get("lead") or None, chip=a.get("chip", False)))
    if name == "song":
        return session.song_json(a.get("mute") or ())
    if name == "likeness":
        return to_json(session.likeness)
    if name == "chip":
        return session.chip_wav(clio_synth, a.get("mute") or ())
    if name == "stems":
        return session.chip_stems(clio_synth)
    if name == "original":
        return session.original_wav(a.get("colour", "band"))
    if name == "midi":
        return session.midi_bytes()
    raise ValueError("unknown command " + name)
`;

async function init() {
  say("Fetching Python");
  const { loadPyodide } = await import(INDEX + "pyodide.mjs");      // Pyodide runs in module workers only
  pyodide = await loadPyodide({ indexURL: INDEX });
  say("Loading eigenchip");
  const manifest = await (await fetch(ROOT + "web/manifest.json", { cache: "no-cache" })).json();
  const wanted = manifest.package.map((p) => [p, p]).concat(Object.entries(manifest.vendor).map(([to, from]) => [from, to]));
  const texts = await Promise.all(wanted.map(async ([from]) => {
    const res = await fetch(ROOT + from, { cache: "no-cache" });
    if (!res.ok) throw new Error(`Could not load ${from} (${res.status})`);
    return res.text();
  }));
  wanted.forEach(([, to], i) => {
    const path = "/app/" + to;
    pyodide.FS.mkdirTree(path.slice(0, path.lastIndexOf("/")));
    pyodide.FS.writeFile(path, texts[i]);
  });
  pyodide.globals.set("js_progress", (fraction, text) => postMessage({ type: "progress", fraction, text }));
  pyodide.runPython(BOOT);
  call = pyodide.globals.get("_call");
  const version = pyodide.runPython("eigenchip.__version__");
  say("Loading NumPy");
  try {
    await pyodide.loadPackage("numpy");
    pyodide.runPython("import numpy");
    numpy = true;
  } catch (err) {
    numpy = false;                       // MIDI files still work; sound files and the reference synth do not
  }
  postMessage({ type: "ready", numpy, version, python: pyodide.version });
}

function tidy(err) {
  // the last line of a Python traceback is the part worth reading
  const lines = String((err && err.message) || err).trim().split("\n");
  return lines[lines.length - 1].replace(/^[A-Za-z_.]*(Error|Exception): /, "");
}

self.onmessage = async (event) => {
  const { id, cmd, payload, blob } = event.data;
  try {
    if (cmd === "init") {
      await init();
      postMessage({ id, ok: true });
      return;
    }
    const out = call(cmd, JSON.stringify(payload || {}), blob || null);
    if (typeof out === "string") {
      postMessage({ id, ok: true, json: out });
    } else {
      const bytes = out.toJs();          // Python bytes -> Uint8Array (a copy)
      out.destroy();
      postMessage({ id, ok: true, bytes }, [bytes.buffer]);
    }
  } catch (err) {
    postMessage({ id, ok: false, error: tidy(err) });
  }
};
