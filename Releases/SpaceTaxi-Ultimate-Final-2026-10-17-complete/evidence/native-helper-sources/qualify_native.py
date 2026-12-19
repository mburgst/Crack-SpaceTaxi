"""Original-derived Space Taxi: reproducible no-disk native VICE checks.

Natural coldboot/attract, exhaustive state-injected loader reconstruction and
native callback trajectories are reported separately. Never labels a loader
probe or keyboard-buffer injection as a manually played complete game.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import time
import traceback
from vice_binary import ViceBinary

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
ULTIMATE = HERE.parent
DEFAULT_VICE = Path(r"C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def symbols(path):
    out = {}
    if path.exists():
        for line in path.read_text().splitlines():
            match = re.search(r"(?:\.label\s+)?(\w+)\s*=\s*\$([0-9a-fA-F]+)", line)
            if match:
                out[match.group(1)] = int(match.group(2), 16)
            else:
                match = re.search(r"^al\s+(?:[a-zA-Z]:)?([0-9a-fA-F]+)\s+\.(\w+)",line)
                if match:
                    out[match.group(2)] = int(match.group(1),16)
    return out


def mismatch(actual, expected, origin):
    points = [i for i, (a, b) in enumerate(zip(actual, expected)) if a != b]
    return {"bytes": len(actual), "difference_count": len(points),
            "first_differences": ["${:04X}".format(origin+i) for i in points[:16]],
            "actual_sha256": digest(actual), "expected_sha256": digest(expected),
            "pass": len(actual)==len(expected) and not points}


def save_ram(vice, folder, name):
    ram = vice.memory(0, 65535, "ram")
    output = folder / (name + ".ram")
    output.write_bytes(ram)
    return {"file": output.name, "size": len(ram), "sha256": digest(ram),
            "bank": "ram", "cpu_01": vice.registers()["01"],
            "backing_ram_01": ram[1]}


def drive_resources(vice):
    out = {}
    for name in ("Drive8Type", "AttachDevice8Readonly", "AutostartPrgMode"):
        encoded = name.encode("ascii")
        try:
            value = vice.request(0x51, bytes([len(encoded)])+encoded)
            out[name] = int.from_bytes(value[2:2+value[1]], "little") if value[0] else value[2:].decode("utf-8")
        except RuntimeError as error:
            out[name] = str(error)
    return out


def native_levels(vice, folder, label_map, records, frame_count, mini_enabled=False):
    base = folder / "attract-base.vsf"
    vice.snapshot(base)
    init_taxi = label_map.get("InitializeTaxiState", label_map.get("s_68C8"))
    for ordinal, letter in enumerate("abcdefghijklmnopqrstuvwxy", 1):
        vice.restore(base)
        mini_trace = None
        if mini_enabled:
            vice.write(label_map['TrainerSmallTaxi'], b'\1')
            mini_trace = vice.checkpoint(label_map['MiniTaxiRender'], stop=False)
        vice.write(0x716b, bytes([ord(letter.upper())]))
        vice.write(0x721c, b"\0")
        vice.write(0x5e9d, b"\0")
        vice.write(0x7215, bytes([ordinal]))
        vice.write(0x7213, b"\1\0")
        vice.write(0x71cf, b"\3\3\3\3")
        record = {"letter": letter.upper(), "input_class": "monitor state injection + native execution",
                  "ordinal": ordinal, "checks": {}, "callback_hits": []}
        records.append(record)
        vice.call(label_map.get("MemoryLoadLevel", 0x621f))
        original = (PROJECT / "D64" / ("taxi-mod-"+letter+".prg")).read_bytes()[2:]
        generated = ULTIMATE / "generated" / "levels" / ("taxi-mod-"+letter+".raw")
        if not generated.exists():
            raise FileNotFoundError("Expected generated level contract missing: " + str(generated))
        expected = generated.read_bytes()
        if len(expected)<3000:
            expected += bytes(3000-len(expected))
        actual = vice.memory(0x7530, 0x80e7)
        record["checks"]["generated_level_3000_bytes"] = mismatch(actual, expected, 0x7530)
        record["checks"]["original_screen"] = mismatch(actual[:1000], original[:1000], 0x7530)
        record["checks"]["original_color_low_nibbles"] = mismatch(
            bytes(x&15 for x in actual[1000:2000]), bytes(x&15 for x in original[1000:2000]), 0x7918)
        if mini_enabled:
            mini_payload=(ULTIMATE/'generated/mini-taxi-sprites.bin').read_bytes()
            record['checks']['mini_payload_after_load']=mismatch(vice.memory(0x23c0,0x26bf),mini_payload,0x23c0)
            record['checks']['mini_flag_after_load']=mismatch(vice.memory(label_map['TrainerSmallTaxi'],label_map['TrainerSmallTaxi']),b'\1',label_map['TrainerSmallTaxi'])
        record["title"] = original[0x848:0x85c].decode("ascii", "replace").strip()
        sprite = PROJECT / "D64" / ("sprites-"+letter+".prg")
        if original[0x867]:
            if not sprite.exists():
                raise RuntimeError("Original metadata asks for absent sprite file: " + letter)
            source = sprite.read_bytes()[2:]
            record["checks"]["original_sprite_overlay"] = mismatch(vice.memory(0x2000, 0x2000+len(source)-1), source, 0x2000)
        record["loaded_ram"] = save_ram(vice, folder, "level-"+letter+"-loaded")
        # Break immediately after the original screen/color copies, before HUD edits.
        vice.begin_call(0x62f0)
        vice.resume_until(0x632b)
        screen = vice.memory(0x0400, 0x07e7)
        color = vice.memory(0xd800, 0xdbe7, "io")
        record["checks"]["installed_screen"] = mismatch(screen, original[:1000], 0x0400)
        record["checks"]["installed_color_low_nibbles"] = mismatch(bytes(x&15 for x in color), bytes(x&15 for x in original[1000:2000]), 0xd800)
        vice.resume_until(0x02ff)
        if frame_count:
            if init_taxi is None:
                raise RuntimeError("InitializeTaxiState label is required for callback trajectories")
            callbacks = [vice.checkpoint(address, stop=False) for address in range(0x7d66,0x7d78,3)]
            for address in [0x4248, 0x6946, 0x7d66, 0x6f18, init_taxi, 0x7d69, 0x6906]:
                vice.call(address)
            vice.set_registers(PC=0x5f40)
            for frame in range(frame_count):
                # Move away from a frame-entry PC so its first hit cannot be counted twice.
                vice.run_instructions(1)
                vice.resume_until(0x5f40)
            record["native_game_loop_visits"] = frame_count
            for index, ident in enumerate(callbacks):
                info = vice.checkpoint_info(ident)
                info["slot"] = index+1
                record["callback_hits"].append(info)
                vice.delete_checkpoint(ident)
            record["trajectory_ram"] = save_ram(vice, folder, "level-"+letter+"-trajectory")
            vice.screenshot(folder / ("level-"+letter+".png"))
        if mini_enabled:
            record['checks']['mini_payload_after_callbacks']=mismatch(vice.memory(0x23c0,0x26bf),mini_payload,0x23c0)
            record['checks']['mini_flag_after_callbacks']=mismatch(vice.memory(label_map['TrainerSmallTaxi'],label_map['TrainerSmallTaxi']),b'\1',label_map['TrainerSmallTaxi'])
            record['mini_renderer']=vice.checkpoint_info(mini_trace)
            vice.delete_checkpoint(mini_trace)
            assert record['mini_renderer']['hits']>0, 'Mini renderer was never reached for '+letter
            gates={hex(a):vice.memory(a,a)[0] for a in [0x721c,0x5e9d,0x7164]}
            record['mini_mode_gates']=gates
            if not any(gates.values()):
                pointers=[0xc0,0xc1,0xdc,0xdd,*range(0xd1,0xd9)]
                pointer_map=dict(zip(pointers,range(0x8f,0x9b)))
                for engine,hardware in [(0x7197,0x07f8),(0x7199,0x07fa)]:
                    pointer=vice.memory(engine,engine)[0]
                    record['checks']['mini_pointer_'+hex(hardware)]=mismatch(vice.memory(hardware,hardware),bytes([pointer_map.get(pointer,pointer)]),hardware)
        record["pass"] = all(check["pass"] for check in record["checks"].values())
        print("level", letter.upper(), "PASS" if record["pass"] else "FAIL", flush=True)


def natural_demos(vice, folder, frames, records):
    """Follow attract playback until level changes, bounded by frame visits."""
    previous = None
    for frame in range(frames):
        module = vice.memory(0x716b,0x716b)[0]
        if module != previous:
            previous = module
            name = chr(module) if 65<=module<=90 else str(module)
            entry = {"frame_visit": frame, "module": name,
                     "demo_flag":vice.memory(0x721c,0x721c)[0],
                     "state":save_ram(vice,folder,"natural-demo-"+str(frame)+"-"+name)}
            records.append(entry)
            vice.screenshot(folder / ("natural-demo-"+str(frame)+"-"+name+".png"))
        vice.run_instructions(1)
        vice.resume_until(0x5f40,timeout=60)


def native_demo_loaders(vice,folder,label_map,records):
    base=folder/"attract-base.vsf"
    for letter in "hmst":
        vice.restore(base)
        vice.write(0x716b,bytes([ord(letter.upper())]))
        vice.write(0x721c,b"\1")
        vice.write(0x5e9d,b"\0")
        vice.call(label_map.get("MemoryLoadLevel",0x621f))
        source=(PROJECT/"D64"/("demo-"+letter+".prg")).read_bytes()[2:]
        actual=vice.memory(0x0902,0x0902+len(source)-1)
        record={"letter":letter.upper(),"input_class":"monitor-seeded selection + native resident demo loader",
                "payload":mismatch(actual,source,0x0902),"original_length":len(source),
                "initial_command":vice.memory(0x4740,0x4740)[0],"expected_initial_command":source[1]}
        record["pass"]=record["payload"]["pass"] and record["initial_command"]==source[1]
        records.append(record)
        print("demo loader",letter.upper(),"PASS" if record["pass"] else "FAIL",flush=True)


def qualify(prg, machine, args):
    raw = prg.read_bytes()
    folder = args.output / (prg.stem + "-" + machine)
    folder.mkdir(parents=True,exist_ok=True)
    report = {"schema":1,"status":"running","candidate":str(prg.resolve()),
              "candidate_sha256":digest(raw),"candidate_size":len(raw),
              "machine":machine,"emulator":"VICE x64sc 3.10",
              "disk_attached":False,"coldboot":{},"natural_attract":[],"levels":[],"demo_loaders":[],
              "limitations":["Native emulator evidence; physical hardware was not tested.",
                 "Exhaustive loader and level callback cases use monitor-injected game state.",
                 "Keyboard feed is GETIN-buffer input and does not prove physical CIA keyboard scanning.",
                 "Complete manually played game, multiplayer ending and all rare callback events remain separate gates."]}
    report['mini_enabled']=args.mini_enabled
    report['test_script_sha256']=digest(Path(__file__).read_bytes())
    began = time.monotonic()
    try:
        with ViceBinary(args.vice, folder/"vice.log",machine) as vice:
            report["vice_command_line"] = vice.command_line
            report["vice_binary_info"] = vice.request(0x85).hex()
            report["ram_bank_ids"] = vice.banks
            report["resources"] = drive_resources(vice)
            disk_guards = [vice.checkpoint(0xffd5), vice.checkpoint(0xffd8)]
            if ".dali" in prg.stem:
                vice.autostart(prg)
                report["launch_class"]="VICE autostartprgmode1 coldboot of Dali SFX PRG"
            else:
                report["launch_class"]=vice.load_ram_basic(prg)
            vice.resume_until(0x47e4,timeout=60)
            report["coldboot"]["title_ram"] = save_ram(vice,folder,"title")
            report["coldboot"]["title_display"] = vice.screenshot(folder/"title.png")
            vice.resume_until(0x5f40,timeout=60)
            report["coldboot"]["attract_ram"] = save_ram(vice,folder,"attract")
            vice.screenshot(folder/"attract.png")
            report["coldboot"]["pass"] = True
            report["coldboot"]["module"] = chr(vice.memory(0x716b,0x716b)[0])
            if args.natural_frames:
                natural_demos(vice,folder,args.natural_frames,report["natural_attract"])
            label_map=symbols(args.labels)
            native_levels(vice,folder,label_map,report["levels"],args.level_frames,args.mini_enabled)
            native_demo_loaders(vice,folder,label_map,report["demo_loaders"])
            report["kernal_disk_calls"] = [vice.checkpoint_info(ident) for ident in disk_guards]
            report["status"] = "passed" if all(level["pass"] for level in report["levels"]) and all(demo["pass"] for demo in report["demo_loaders"]) and all(info["hits"]==0 for info in report["kernal_disk_calls"]) else "failed"
    except Exception as error:
        report["status"]="failed"
        report["error"]=str(error)
        report["traceback"]=traceback.format_exc()
        print("FAIL",prg.name,machine,str(error),flush=True)
    report["elapsed_seconds"]=round(time.monotonic()-began,3)
    (folder/"qualification.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report


def main():
    from concurrent.futures import ThreadPoolExecutor
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prg",type=Path,action="append")
    parser.add_argument("--vice",type=Path,default=DEFAULT_VICE)
    parser.add_argument("--labels",type=Path,default=ULTIMATE/"build"/"SpaceTaxi.labels")
    parser.add_argument("--output",type=Path,default=HERE/"evidence"/"native")
    parser.add_argument("--machine",choices=["pal","ntsc"],action="append")
    parser.add_argument("--level-frames",type=int,default=32)
    parser.add_argument("--natural-frames",type=int,default=0)
    parser.add_argument("--mini-enabled",action="store_true",help="Seed M ON for every level and check resident mini sprites/renderer/pointers")
    parser.add_argument("--jobs",type=int,choices=[1,2,3,4],default=1,
                        help="Independent VICE instances, each with its own port/output")
    args=parser.parse_args()
    prgs=args.prg or [ULTIMATE/"build"/"SpaceTaxi-Ultimate.prg",ULTIMATE/"build"/"SpaceTaxi-Ultimate.dali.prg"]
    cases=[]
    for prg in prgs:
        if not prg.exists():
            parser.error("Build candidate first: "+str(prg))
        for machine in args.machine or ["pal"]:
            cases.append((prg,machine))
    if len(set((str(prg.resolve()),machine) for prg,machine in cases))!=len(cases):
        parser.error("Duplicate candidate/machine would share an output directory")
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures=[pool.submit(qualify,prg,machine,args) for prg,machine in cases]
        results=[future.result() for future in futures]
    raise SystemExit(0 if all(result["status"]=="passed" for result in results) else 1)


if __name__=="__main__":
    main()
