"""Run metadata, memory reserve and immutable output checks."""
import importlib.metadata
import json
import platform
import shutil
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import psutil

from .data import digest, guard
from .audit import require

ROOT = Path(__file__).resolve().parents[1]


def write(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False)+"\n", encoding="utf8")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def source():
    files = [*sorted((ROOT/"voucher_switch").glob("*.py")), ROOT/"requirements.txt",
             ROOT/"docs/protocol.md", ROOT/"docs/design.md", ROOT/"docs/data.md"]
    return {p.relative_to(ROOT).as_posix():digest(p) for p in files}


def environment():
    packages = [s.split("==")[0] for s in (ROOT/"requirements.txt").read_text().splitlines()]
    return dict(python=platform.python_version(), system=platform.system(), machine=platform.machine(),
                packages={p: importlib.metadata.version(p) for p in packages}, threads=2)


def outputs(folder):
    return {p.name:digest(p) for p in folder.iterdir() if p.is_file()
            and p.name not in ("INCOMPLETE", "manifest.json")}


def load_run(folder, command):
    require(folder.is_dir() and not (folder/"INCOMPLETE").exists() and
            (folder/"manifest.json").is_file(), "incomplete run")
    m = read(folder/"manifest.json")
    require(m["command"] in command and m["outputs"] == outputs(folder), "altered outputs")
    return m


class Run:
    def __init__(self, path, command):
        self.path = path
        self.done = threading.Event()
        self.process = psutil.Process()
        self.start = time.monotonic()
        self.available = psutil.virtual_memory().available
        self.disk = self.free = shutil.disk_usage(path.parent.resolve() if path.parent.exists() else ".").free
        self.peak = 0
        self.meta = dict(command=command, protocol="1.0", source=source(), environment=environment(),
                         start_utc=datetime.now(timezone.utc).isoformat())

    def sample(self):
        mem = self.process.memory_info()
        self.peak = max(self.peak, getattr(mem,"peak_wset",mem.rss), mem.rss)
        self.available = min(self.available, psutil.virtual_memory().available)
        self.free = min(self.free, shutil.disk_usage(self.path).free)

    def watch(self):
        while not self.done.wait(.2):
            self.sample()
            if self.available < 2*2**30:
                import _thread
                _thread.interrupt_main()
                return

    def __enter__(self):
        guard()
        self.path.mkdir(parents=True, exist_ok=False)
        (self.path/"INCOMPLETE").touch()
        self.worker = threading.Thread(target=self.watch, daemon=True)
        self.worker.start()
        return self.meta

    def __exit__(self, typ, exc, tb):
        self.done.set()
        self.worker.join()
        self.sample()
        if self.available < 2*2**30:
            raise MemoryError("reserve")
        if typ is None:
            self.meta.update(seconds=round(time.monotonic()-self.start,3), peak_bytes=self.peak,
                             minimum_available_bytes=self.available, disk_drop_bytes=max(0,self.disk-self.free),
                             outputs=outputs(self.path))
            write(self.path/"manifest.json",self.meta)
            (self.path/"INCOMPLETE").unlink()
