"""Build the patched disc: build/kitarou_en.cue + .bin from rom/.

    python -X utf8 build.py              -> build/kitarou_en.cue
    python -X utf8 build.py --out DIR    build into DIR instead

The disc is unpacked with dumpsxiso, DATA.FAD is split into sections and repacked (tools/fad.py, which rewrites the
index in the EXE), and mkpsxiso writes the image. Nothing is edited yet, so the output equals the dump
(tests/test_identity.py).
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(ROOT, "tools"))
import check_rom  # noqa: E402
import fad  # noqa: E402

NAME = "kitarou_en"


def tool(name):
    found = glob.glob(os.path.join(ROOT, "tools", "mkpsxiso", "*", name + (".exe" if os.name == "nt" else "")))
    if len(found) != 1:
        sys.exit(f"{name} not found: python -X utf8 tools/skill.py fetch_emu.py mkpsxiso")
    return found[0]


def run(cwd, *cmd):
    # stdin=DEVNULL: without it Windows Python reads the parent's handle, which may be invalid (no console)
    done = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
    if done.returncode:
        sys.exit(f"{os.path.basename(cmd[0])} failed ({done.returncode}):\n{done.stdout}{done.stderr}")


def read(path):
    with open(path, "rb") as f:
        return f.read()


def write(path, data):
    with open(path, "wb") as f:
        f.write(data)


def build(out):
    """Write out/kitarou_en.bin and .cue; returns the .cue path."""
    check_rom.check()
    out = os.path.abspath(out)
    work = os.path.join(out, "disc")
    outputs = [os.path.join(out, NAME + ext) for ext in (".bin", ".cue")]
    for path in outputs:  # a failed build must not leave the last good image behind
        if os.path.exists(path):
            os.remove(path)
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work)
    dump = glob.glob(os.path.join(ROOT, "rom", "*.cue"))
    if len(dump) != 1:
        sys.exit(f"expected exactly one rom/*.cue, found {len(dump)}")
    # -x must stay relative: dumpsxiso writes it into layout.xml as given
    run(work, tool("dumpsxiso"), "-x", "tree", "-s", "layout.xml", dump[0])

    tree = os.path.join(work, "tree")
    exe_path, fad_path = os.path.join(tree, fad.EXE_NAME), os.path.join(tree, fad.FAD_NAME)
    exe = read(exe_path)
    blobs = [fad.pack_entry(fad.unpack_entry(e)) for e in fad.entries(exe, read(fad_path))]
    exe, archive = fad.pack(exe, blobs)
    write(exe_path, exe)
    write(fad_path, archive)

    run(out, tool("mkpsxiso"), "-y", "-o", NAME + ".bin", "-c", NAME + ".cue", os.path.join("disc", "layout.xml"))
    shutil.rmtree(work)
    for path in outputs:
        if not os.path.isfile(path):
            sys.exit(f"mkpsxiso wrote no {path}")
    return outputs[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.path.join(ROOT, "build"))
    print(build(ap.parse_args().out))


if __name__ == "__main__":
    main()
