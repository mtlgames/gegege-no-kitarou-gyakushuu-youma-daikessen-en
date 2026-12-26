"""Build the patched disc: build/kitarou_en.cue + .bin from rom/.

    python -X utf8 build.py              -> build/kitarou_en.cue
    python -X utf8 build.py --marker     -> build/marker/kitarou_en.cue, every string replaced by a marker line
    python -X utf8 build.py --out DIR    build into DIR instead

The disc is unpacked with dumpsxiso, DATA.FAD is split into sections, the font and text sections are replaced
(tools/entext.py; an untranslated string becomes a marker line), the pictures with Japanese lettering are redrawn
(tools/gfx.py), the archive is repacked (tools/fad.py, which rewrites
the index in the EXE), src/text.asm is assembled over the EXE and mkpsxiso writes the image. Without the edits the
output equals the dump (tests/test_identity.py).
"""
import argparse
import glob
import os
import shutil
import struct
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(ROOT, "tools"))
import check_rom  # noqa: E402
import entext  # noqa: E402
import fad  # noqa: E402
import gametext  # noqa: E402
import gfx  # noqa: E402

NAME = "kitarou_en"
# What src/text.asm writes: the drawer it replaces, and the one call into it (jal 0x80033818) that it rewrites
DRAWER, CALL, ORIGINAL_CALL = (0x80033794, 0x8003393C), 0x8003377C, 0x0C00CE06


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


def insert_text(entries, markers):
    """The entries with the English font (entry 0) and text sections."""
    english = entext.sections(gametext.load(), markers)
    out = []
    for i, secs in enumerate(entries):
        new = {fad.T_FONT: entext.font_section()} if i == 0 else {fad.T_TEXT: english[i]} if i in english else {}
        if not new.keys() <= {typ for typ, _ in secs}:
            sys.exit(f"entry {i} has no section of type {list(new)}")
        out.append([(typ, new.get(typ, data)) for typ, data in secs])
    return out


def assemble(tree):
    """src/text.asm over the EXE in tree."""
    exe = os.path.join(ROOT, "tools", "armips", "armips.exe" if os.name == "nt" else "armips")
    if not os.path.isfile(exe):
        sys.exit("armips not found: python -X utf8 tools/skill.py fetch_emu.py armips")
    run(tree, exe, os.path.join(ROOT, "src", "text.asm"), "-root", tree, "-erroronwarning")


def build(out, edits=True, markers=False):
    """Write out/kitarou_en.bin and .cue; returns the .cue path. edits=False rebuilds the original disc."""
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
    call = struct.unpack_from("<I", exe, CALL - fad.EXE_BASE)[0]
    if call != ORIGINAL_CALL:
        sys.exit(f"the drawer's call at {CALL:#x} is {call:#010x}, expected {ORIGINAL_CALL:#010x}")
    entries = [fad.unpack_entry(e) for e in fad.entries(exe, read(fad_path))]
    if edits:
        entries = insert_text(entries, markers)
        if not markers:  # the marker tour compares text dots; a wide boss name would cover some in the string viewer
            entries = gfx.apply(entries)
        exe = entext.patch_exe(exe, gametext.load(), markers)
    exe, archive = fad.pack(exe, [fad.pack_entry(e) for e in entries])
    write(exe_path, exe)
    write(fad_path, archive)
    if edits:
        assemble(tree)

    run(out, tool("mkpsxiso"), "-y", "-o", NAME + ".bin", "-c", NAME + ".cue", os.path.join("disc", "layout.xml"))
    shutil.rmtree(work)
    for path in outputs:
        if not os.path.isfile(path):
            sys.exit(f"mkpsxiso wrote no {path}")
    return outputs[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", help="default: build, or build/marker with --marker")
    ap.add_argument("--marker", action="store_true", help="a marker line in place of every string")
    args = ap.parse_args()
    print(build(args.out or os.path.join(ROOT, "build", *(["marker"] if args.marker else [])), markers=args.marker))


if __name__ == "__main__":
    main()
