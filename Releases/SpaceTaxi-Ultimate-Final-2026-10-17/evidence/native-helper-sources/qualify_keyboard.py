"""VICE CIA keyboard-matrix qualification using same-session KEYBOARD snapshots.

Only the emulated keyboard matrix is changed during input sequences. Neither
GETIN-buffer injection nor direct writes to KERNAL input variables are used.
Gameplay begins through the original menus using emulated joystick port pins.
This tests VICE's CIA/KERNAL path; it does not constitute physical hardware proof.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import time
import traceback

from qualify_native import DEFAULT_VICE, symbols
from vice_binary import ViceBinary

HERE = Path(__file__).resolve().parent
ULTIMATE = HERE.parent
KEYS = {"F1": (0, 4), "F3": (0, 5), "F5": (0, 6),
        "F7": (0, 3), "L": (5, 2), "N": (4, 7)}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot_modules(data):
    if not data.startswith(b"VICE Snapshot File\x1a"):
        raise ValueError("Not a VICE snapshot")
    offset = 37
    if data[offset:offset+13] == b"VICE Version\x1a":
        offset += 21
    result = {}
    while offset < len(data):
        if offset+22 > len(data):
            raise ValueError("Truncated snapshot module header")
        name = data[offset:offset+16].split(b"\0", 1)[0].decode("ascii")
        major, minor = data[offset+16:offset+18]
        size = struct.unpack_from("<I", data, offset+18)[0]
        if size < 22 or offset+size > len(data):
            raise ValueError("Invalid snapshot module size for " + name)
        result[name] = {"offset": offset, "size": size, "major": major, "minor": minor}
        offset += size
    return result


def replace_matrix(data, pressed):
    module = snapshot_modules(data)["KEYBOARD"]
    if (module["major"], module["minor"], module["size"]) != (1, 1, 118):
        raise ValueError("Unsupported KEYBOARD snapshot schema: " + repr(module))
    rows, columns = [0]*16, [0]*8
    for name in pressed:
        row, column = KEYS[name]
        rows[row] |= 1 << column
        columns[column] |= 1 << row
    payload = struct.pack("<24I", *(rows+columns))
    offset = module["offset"]+22
    out = bytearray(data)
    out[offset:offset+96] = payload
    assert out[:offset] == data[:offset] and out[offset+96:] == data[offset+96:]
    return bytes(out), {"module": module, "pressed": list(pressed),
                        "keyarr": rows, "rev_keyarr": columns,
                        "changed_byte_offsets": [i for i,(a,b) in enumerate(zip(data,out)) if a != b],
                        "other_snapshot_bytes_unchanged": True}


def set_matrix(vice, folder, label, pressed):
    before_path = folder/(label+"-before.vsf")
    after_path = folder/(label+"-matrix.vsf")
    before_ram = vice.memory(0,65535)
    before_registers = vice.registers()
    vice.snapshot(before_path)
    before = before_path.read_bytes()
    after, record = replace_matrix(before, pressed)
    after_path.write_bytes(after)
    vice.restore(after_path)
    after_ram = vice.memory(0,65535)
    after_registers = vice.registers()
    assert before_ram == after_ram, "Matrix restore unexpectedly changed C64 RAM"
    assert before_registers["PC"] == after_registers["PC"]
    record.update({"before": before_path.name, "after": after_path.name,
                   "before_sha256": digest(before), "after_sha256": digest(after),
                   "c64_ram_unchanged": True, "pc_unchanged": True,
                   "kernal_c5_before_scanning": vice.memory(0xc5,0xc5)[0],
                   "kernal_c6_before_scanning": vice.memory(0xc6,0xc6)[0]})
    return record


def game_state(vice, labels):
    return {"pc": vice.registers()["PC"], "sp": vice.registers()["SP"],
            "matrix_key_c5": vice.memory(0xc5,0xc5)[0],
            "buffer_count_c6": vice.memory(0xc6,0xc6)[0],
            "gravity_disabled": vice.memory(labels["TrainerNoGravity"],labels["TrainerNoGravity"])[0],
            "trainer_physical_latch": vice.memory(labels["TrainerPhysicalKey"],labels["TrainerPhysicalKey"])[0],
            "trainer_last_petscii": vice.memory(labels["TrainerLastPetKey"],labels["TrainerLastPetKey"])[0],
            "module": chr(vice.memory(0x716b,0x716b)[0]),
            "level_counter": vice.memory(0x7215,0x7215)[0],
            "demo_flag": vice.memory(0x721c,0x721c)[0],
            "crash_phase": vice.memory(0x7164,0x7164)[0]}


def game_frame(vice):
    # Avoid treating a checkpoint at the current PC as an executed frame.
    vice.run_instructions(1)
    vice.resume_until(0x5f40,timeout=30)


def wait_scanned(vice, labels, report, phase, predicate, limit=32):
    # A restored matrix changes CIA pin connections immediately. The KERNAL
    # consumes them at its next timer IRQ; do not assume its scan has completed
    # at the very next game-loop checkpoint.
    for frame in range(limit):
        game_frame(vice)
        state=game_state(vice,labels)
        state.update({"phase":phase,"frame":frame+1})
        report["frames"].append(state)
        if predicate(state): return state
    raise AssertionError("KERNAL did not complete input phase " + phase)


def resource_integer(vice, name, value):
    # Official binary-monitor resource command, not a C64 memory write.
    encoded=name.encode("ascii")
    vice.request(0x52,bytes([1,len(encoded)])+encoded+b"\4"+struct.pack("<I",value))


def joyport_pins(vice, value, report, phase):
    # C64 JOYPORT_2 is enum index 1. I/O-simulation bits are active low:
    # neutral $1F, fire $0F, down $1D. This drives CIA input connections.
    vice.request(0xa2,struct.pack("<HH",1,value))
    report["menu_inputs"].append({"phase":phase,"command":"joyport set 0xA2",
                                  "port_index":1,"active_low_pins":value,
                                  "pc":vice.registers()["PC"]})


def prepare_game(vice, prg, labels, folder=None, report=None):
    """Coldboot through original fire/cabbies/shift menus without RAM/PC edits."""
    if folder is None: folder=vice.log.parent
    if report is None: report={}
    report["menu_inputs"]=[]
    vice.autostart(prg)
    vice.resume_until(0x47e4,timeout=90)
    report["title"]={"pc":vice.registers()["PC"],"demo_flag":vice.memory(0x721c,0x721c)[0]}
    vice.screenshot(folder/"natural-title.png")
    resource_integer(vice,"JoyPort2Device",37)
    joyport_pins(vice,0x0f,report,"Title fire press")
    vice.resume_until(0x445d,timeout=30)
    joyport_pins(vice,0x1f,report,"Title fire release at original menu debounce")
    vice.resume_until(0x52f7,timeout=30)
    assert vice.memory(0x7213,0x7213)[0] == 0, "Original menu should default to one cabbie"
    vice.screenshot(folder/"natural-cabbies.png")
    joyport_pins(vice,0x0f,report,"Select one cabbie")
    vice.resume_until(0x445d,timeout=30)
    joyport_pins(vice,0x1f,report,"Cabbies fire release at original menu debounce")
    vice.resume_until(0x54f8,timeout=30)
    assert vice.memory(0x7221,0x7221)[0] == 0, "Original menu should default to morning shift"
    for shift in range(1,4):
        joyport_pins(vice,0x1d,report,"Shift down press "+str(shift))
        vice.run_instructions(1)
        vice.resume_until(0x54f3,timeout=30)
        joyport_pins(vice,0x1f,report,"Shift down release "+str(shift))
        assert vice.memory(0x7221,0x7221)[0] == shift
        vice.resume_until(0x54f8,timeout=30)
    vice.screenshot(folder/"natural-standard-shift.png")
    joyport_pins(vice,0x0f,report,"Select standard 24-hour shift")
    vice.run_instructions(1)
    vice.resume_until(0x5f18,timeout=30)
    joyport_pins(vice,0x1f,report,"Gameplay fire release")
    resource_integer(vice,"JoyPort2Device",1)
    vice.resume_until(0x5f40,timeout=60)
    report["natural_gameplay"]={"players":vice.memory(0x7213,0x7213)[0],
                                "shift":vice.memory(0x7221,0x7221)[0],
                                "state":game_state(vice,labels)}
    assert report["natural_gameplay"]["players"] == 1
    assert report["natural_gameplay"]["shift"] == 4
    assert report["natural_gameplay"]["state"]["demo_flag"] == 0
    assert report["natural_gameplay"]["state"]["module"] == "Q"
    vice.screenshot(folder/"natural-gameplay.png")
    return report


def qualify(args):
    began = time.monotonic()
    folder = args.output.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    labels = symbols(args.labels)
    report = {"schema":1,"status":"running","candidate":str(args.prg.resolve()),
              "candidate_sha256":digest(args.prg.read_bytes()),"machine":args.machine,
              "input_class":"same-session VICE KEYBOARD snapshot matrix changes + native CIA/KERNAL scanning",
              "no_getin_feed":True,"no_kernal_input_variable_writes":True,
              "hardware_claim":False,"setup":"Coldboot through original title/cabbies/shift menus using emulated joystick pins",
              "no_gameplay_or_checksum_injection":True,"no_cpu_register_writes":True,
              "limits":["Input changes are injected into emulator matrix state, not host keyboard events.",
                        "No physical C64 hardware was used.",
                        "This is a trainer/input test, not a complete played game."],
              "matrix_changes":[],"frames":[],"checks":{}}
    try:
        with ViceBinary(args.vice,folder/"vice.log",args.machine) as vice:
            report["vice_command_line"] = vice.command_line
            disk_guards=[vice.checkpoint(0xffd5),vice.checkpoint(0xffd8)]
            report["kernal_disk_guard_scope"]="Before PRG autostart through title, menus, keyboard tests and next-level gameplay"
            prepare_game(vice,args.prg,labels,folder,report)
            report["checks"]["natural_menu_start_reaches_active_gameplay"] = True
            report["initial"] = game_state(vice,labels)
            assert report["initial"]["gravity_disabled"] == 0

            report["matrix_changes"].append(set_matrix(vice,folder,"f1-first-press",["F1"]))
            wait_scanned(vice,labels,report,"F1 initial scan",
                         lambda s:s["matrix_key_c5"]==4 and s["gravity_disabled"]==1)
            for frame in range(args.hold_frames):
                game_frame(vice)
                state = game_state(vice,labels)
                state.update({"phase":"F1 held","frame":frame+1})
                report["frames"].append(state)
                assert state["matrix_key_c5"] == 4, "KERNAL scanner did not see actual F1 matrix key"
                assert state["gravity_disabled"] == 1, "F1 held changed toggle more than once"
            report["checks"]["f1_press_and_hold_once"] = True
            vice.screenshot(folder/"f1-held.png")

            report["matrix_changes"].append(set_matrix(vice,folder,"f1-release",[]))
            wait_scanned(vice,labels,report,"F1 release scan",lambda s:s["matrix_key_c5"]==0x40)
            for frame in range(3):
                game_frame(vice)
                state=game_state(vice,labels);state.update({"phase":"F1 released","frame":frame+1})
                report["frames"].append(state)
                assert state["matrix_key_c5"] == 0x40
                assert state["gravity_disabled"] == 1
            report["checks"]["f1_release_scanned"] = True

            report["matrix_changes"].append(set_matrix(vice,folder,"f1-second-press",["F1"]))
            wait_scanned(vice,labels,report,"F1 repress scan",
                         lambda s:s["matrix_key_c5"]==4 and s["gravity_disabled"]==0)
            for frame in range(3):
                game_frame(vice)
                state=game_state(vice,labels);state.update({"phase":"F1 repressed","frame":frame+1})
                report["frames"].append(state)
                assert state["matrix_key_c5"] == 4
                assert state["gravity_disabled"] == 0
            report["checks"]["f1_repress_toggles_off"] = True

            report["matrix_changes"].append(set_matrix(vice,folder,"before-n-release",[]))
            wait_scanned(vice,labels,report,"Before N release scan",lambda s:s["matrix_key_c5"]==0x40)
            for _ in range(3): game_frame(vice)
            before = game_state(vice,labels)
            expected_module = chr(vice.memory(0x5273,0x5273)[0])
            report["matrix_changes"].append(set_matrix(vice,folder,"n-press",["N"]))
            # Stop at the original exit route before any following load; the
            # actual frame handler must have received the scanner-produced N.
            vice.run_instructions(1)
            vice.resume_until(0x6bfd,timeout=30)
            exit_state=game_state(vice,labels)
            report["skip_exit"] = exit_state
            assert exit_state["matrix_key_c5"] == 39, "N matrix key was not scanned"
            assert exit_state["trainer_last_petscii"] == 0x4e, "Exit was not caused by the N trainer"
            assert exit_state["sp"] == before["sp"], "N exit changed the main-loop stack"
            report["checks"]["n_matrix_key_enters_original_exit_with_balanced_stack"] = True
            report["matrix_changes"].append(set_matrix(vice,folder,"n-release",[]))
            vice.resume_until(0x5f40,timeout=60)
            after=game_state(vice,labels)
            report["skip_result"]={"before":before,"after":after,"expected_module":expected_module}
            assert after["level_counter"] == before["level_counter"]+1, "N did not advance level progress"
            assert after["module"] == expected_module, "N loaded " + after["module"] + " instead of " + expected_module
            report["checks"]["n_loads_original_next_level"] = True
            vice.screenshot(folder/"n-next-level.png")
            final_ram=vice.memory(0,65535)
            (folder/"final.ram").write_bytes(final_ram)
            report["final_ram_sha256"] = digest(final_ram)
            report["kernal_disk_calls"]=[vice.checkpoint_info(ident) for ident in disk_guards]
            assert all(info["hits"]==0 for info in report["kernal_disk_calls"]), "Natural input path called KERNAL LOAD/SAVE"
            report["checks"]["natural_menu_and_keyboard_path_has_no_disk_calls"] = True
            report["status"]="passed"
    except Exception as error:
        report.update({"status":"failed","error":str(error),"traceback":traceback.format_exc()})
    report["elapsed_seconds"] = round(time.monotonic()-began,3)
    (folder/"keyboard_qualification.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prg",type=Path,default=ULTIMATE/"build/SpaceTaxi-Ultimate.dali.prg")
    parser.add_argument("--labels",type=Path,default=ULTIMATE/"build/SpaceTaxi.labels")
    parser.add_argument("--vice",type=Path,default=DEFAULT_VICE)
    parser.add_argument("--machine",choices=["pal","ntsc"],default="pal")
    parser.add_argument("--hold-frames",type=int,default=24)
    parser.add_argument("--output",type=Path,default=ULTIMATE/"evidence/keyboard-pal")
    args=parser.parse_args()
    result=qualify(args)
    print(json.dumps({k:result[k] for k in ["status","candidate_sha256","checks","elapsed_seconds"]},indent=2),flush=True)
    if result["status"]!="passed":
        print(result.get("error"),flush=True)
        raise SystemExit(1)


if __name__=="__main__": main()
