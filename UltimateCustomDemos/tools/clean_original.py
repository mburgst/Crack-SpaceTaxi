"""Derive conservative Space Taxi assets from the original disk, with liveness proof.

No Legacy, Downloads, SID extraction, or other crack is a build input. Output
addresses remain original addresses; removed module tails need not be copied.
Run with Python 3.9 + py65: python Ultimate/tools/clean_original.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from py65.devices.mpu6502 import MPU
from py65.disassembler import Disassembler

ORIGINAL_DISK_HASH = "456b8124f50e785c4679ef2f7c105f7b44dafb973403e8f22dbdff45ca37659a"
MODULE_ORIGIN = 0x7530
MUSIC_RETAINED = [(0xC160, 0xC75B), (0xCB00, 0xCFA5)]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def addr(value: int) -> str:
    return f"${value:04X}"


def address_range(start: int, end: int, reason: str) -> dict:
    return {"start": addr(start), "end_inclusive": addr(end - 1),
            "end_exclusive": addr(end), "bytes": end - start, "reason": reason}


def read_original_disk(path: Path) -> dict[str, bytes]:
    disk = path.read_bytes()
    require(sha(disk) == ORIGINAL_DISK_HASH, "Original disk hash changed")
    offsets = [0]
    count = 0
    for track in range(1, 36):
        offsets.append(count * 256)
        count += 21 if track <= 17 else 19 if track <= 24 else 18 if track <= 30 else 17

    def sector(track: int, number: int) -> bytes:
        require(1 <= track <= 35, "D64 track out of range")
        limit = 21 if track <= 17 else 19 if track <= 24 else 18 if track <= 30 else 17
        require(0 <= number < limit, "D64 sector out of range")
        start = offsets[track] + number * 256
        return disk[start:start + 256]

    def chain(track: int, number: int) -> bytes:
        visited = set()
        data = []
        while track:
            require((track, number) not in visited, "Cyclic D64 file chain")
            visited.add((track, number))
            block = sector(track, number)
            data.append(block[2:256 if block[0] else block[1] + 1])
            track, number = block[:2]
        return b"".join(data)

    files = {}
    track, number = 18, 1
    visited = set()
    while track:
        require((track, number) not in visited, "Cyclic D64 directory")
        visited.add((track, number))
        block = sector(track, number)
        for slot in range(8):
            offset = slot * 32
            if block[offset + 2] & 7 != 2:
                continue
            name = block[offset + 5:offset + 21].rstrip(b"\xA0").decode("ascii")
            files[name.lower().replace("/", "-") + ".prg"] = chain(*block[offset + 3:offset + 5])
        track, number = block[:2]
    require(len(files) == 51, "Original disk no longer has all 51 PRGs")
    return files


def reachable(memory: list[int], roots: list[int], start: int, end: int) -> dict:
    cpu = MPU(memory=memory)
    disassembler = Disassembler(cpu)
    pending = list(roots)
    code = {}
    references = []
    external = []
    indirect = []
    while pending:
        pc = pending.pop()
        while start <= pc < end and pc not in code:
            mnemonic, mode = cpu.disassemble[memory[pc]]
            size, text = disassembler.instruction_at(pc)
            require(pc + size <= end, f"Instruction crosses end at {addr(pc)}")
            code[pc] = (size, text)
            if mode in ("abs", "abx", "aby", "ind"):
                target = memory[pc + 1] | memory[pc + 2] << 8
                if mnemonic in ("JMP", "JSR"):
                    if mode == "ind":
                        indirect.append((pc, text, target))
                    elif start <= target < end:
                        pending.append(target)
                    else:
                        external.append((pc, text, target))
                else:
                    references.append((pc, text, target, mode))
            if mode == "rel":
                displacement = memory[pc + 1]
                target = (pc + 2 + displacement - (256 if displacement >= 128 else 0)) & 65535
                if start <= target < end:
                    pending.append(target)
                else:
                    external.append((pc, text, target))
            if mnemonic in ("JMP", "RTS", "RTI", "BRK", "???"):
                break
            pc += size
    return {"code": code, "references": references, "external": external, "indirect": indirect}


def music_stream_graph(memory: list[int]) -> dict:
    """Conservative traversal of the original player bytecode, including both
    outcomes of conditional jumps/returns. Calls preserve a bounded return stack.
    The player instruction sequence CD56-CD62 decodes command type as below.
    """
    roots = [memory[p] | memory[p + 1] << 8 for p in range(0xCB40, 0xCB52, 2)]
    # CB00 seeds three voice pointers at root, root|3, and (root|3)^5.
    voice_roots = [p for root in roots for p in (root, root | 3, (root | 3) ^ 5)]
    queue = [(pc, ()) for pc in voice_roots]
    visited = set()
    read_bytes = set()
    while queue:
        pc, stack = queue.pop()
        if (pc, stack) in visited:
            continue
        visited.add((pc, stack))
        require(0xC160 <= pc < 0xC75B, f"Music graph enters removed data at {addr(pc)}")
        value = memory[pc]
        read_bytes.add(pc)
        if value == 0x80:
            continue
        if value & 0x7F < 0x61:
            queue.append((pc + 1, stack))
            continue
        command = (value & 31) | ((value & 0x80) >> 2)
        if command >= 0x30:
            size = 8 if command == 0x30 else 3
            read_bytes.update(range(pc, pc + size))
            queue.append((pc + size, stack))
        elif command >= 0x20 or 0x0C <= command < 0x10:
            queue.append((pc + 1, stack))
        elif command >= 0x10:
            read_bytes.add(pc + 1)
            queue.append((pc + 2, stack))
        else:
            condition = command & 3
            # CE68: values 0/1 are unconditional; 2/3 depend on counters.
            if condition >= 2:
                queue.append((pc + (3 if command < 8 else 1), stack))
            if command >= 8:
                if stack:
                    queue.append((stack[-1], stack[:-1]))
            else:
                read_bytes.update((pc + 1, pc + 2))
                offset = memory[pc + 1] | memory[pc + 2] << 8
                target = (pc + offset) & 65535
                if command >= 4:
                    require(len(stack) < 4, "Unbounded original music call depth")
                    queue.append((target, stack + (pc + 3,)))
                else:
                    queue.append((target, stack))
    require(max(read_bytes) == 0xC75A, "Unexpected last original music stream byte")
    return {"song_roots": [addr(p) for p in roots], "voice_roots": [addr(p) for p in voice_roots], "state_count": len(visited),
            "referenced_stream_bytes": len(read_bytes), "last_stream_byte": addr(max(read_bytes)),
            "conditional_flow": "Both outcomes retained; all nine roots traversed"}


def music_semantic_trace(payload: bytes, frames: int = 3200) -> list[dict]:
    fetch_sites = {0xCC9E: 0, 0xCD10: 0, 0xCD58: 0, 0xCD88: 0,
                   0xCDB7: 0, 0xCDC8: 0, 0xCE4C: 1, 0xCE58: 2}
    reports = []
    for song in range(9):
        memory = [0] * 65536
        memory[0xC000:0xC000 + len(payload)] = payload
        memory[0x314], memory[0x315], memory[0xCB01] = 0x31, 0xEA, song
        cpu = MPU(memory=memory)
        cpu.sp = 0xFD
        memory[0x1FE], memory[0x1FF] = 0xFF, 0x0F
        cpu.pc = 0xCB00
        steps = 0
        while cpu.pc != 0x1000:
            cpu.step()
            steps += 1
            require(steps < 10000, "Music selector does not return")
        digest = hashlib.sha256()
        read_addresses = set()
        states = set()
        repeated = False
        for frame in range(frames):
            memory[0xA2] = (frame + 1) & 255
            cpu.pc = 0xCF52
            steps = 0
            while cpu.pc != 0xEA31:
                if cpu.pc in fetch_sites:
                    address = ((memory[0xFC] | memory[0xFD] << 8) + fetch_sites[cpu.pc]) & 65535
                    require(0xC160 <= address < 0xC75B,
                            f"Song {song} reads removed byte at {addr(address)}")
                    read_addresses.add(address)
                    digest.update(address.to_bytes(2, "little") + bytes([memory[address]]))
                cpu.step()
                steps += 1
                require(steps < 10000, "Original music IRQ does not return to KERNAL")
            digest.update(bytes(memory[0xD400:0xD419]))
            state = (memory[0xA2], bytes(memory[0xCB80:0xCBD8]))
            if state in states:
                repeated = True
                break
            states.add(state)
        reports.append({"song": song, "frames": frame + 1, "state_repeated": repeated,
                        "fetched_bytes": len(read_addresses),
                        "last_fetched_byte": addr(max(read_addresses)), "semantic_sha256": digest.hexdigest()})
    return reports


def save_asset(output: Path, filename: str, original: bytes, cleaned: bytes, origin: int) -> dict:
    path = output / filename
    path.write_bytes(cleaned)
    require(path.read_bytes() == cleaned, "Generated asset write mismatch")
    return {"file": path.name, "origin": addr(origin), "original_payload_bytes": len(original),
            "cleaned_payload_bytes": len(cleaned), "original_payload_sha256": sha(original),
            "cleaned_payload_sha256": sha(cleaned), "removed_payload_bytes": len(original) - len(cleaned)}


def conservative_module_end(memory: list[int], graph: dict) -> tuple[int, dict]:
    """Retain complete 256-byte windows for every indexed operand base.

    Exact table bounds could recover considerably more. Keeping the entire
    possible byte-index window avoids inferring a table size from one visit.
    Indirect SFX reads use fixed nine-byte records ($402D -> $42E9). Dynamic
    graphics pointers are the reviewed screen/colour paths in U and Y.
    """
    require(not graph["indirect"], "Indirect callback control flow cannot be trimmed")
    end = max(p + size for p, (size, _) in graph["code"].items())
    windows = []
    for pc, text, target, mode in graph["references"]:
        if not MODULE_ORIGIN <= target < 0x80E8:
            continue
        extent = 256 if mode in ("abx", "aby") else 1
        exact_waveform_bound = pc == 0x7E45 and target == 0x80B2 and mode == "aby"
        if exact_waveform_bound:
            # ORIGINAL Mystery: LDA $7ECC / AND #$0F / TAY dominates this read.
            # All six callback roots/control and self-modification were audited;
            # no entry can bypass the mask. Keep all16 waveform bytes.
            require(bytes(memory[0x7E3F:0x7E48]) == bytes.fromhex("ADCC7E290FA8B9B280"),
                    "Original Mystery waveform index mask changed")
            extent = 16
        end = max(end, min(0x80E8, target + extent))
        windows.append({"instruction": addr(pc), "text": text, "start": addr(target),
                        "retained_end_exclusive": addr(min(0x80E8, target + extent)),
                        "possible_index": "0..15 (ORIGINAL AND #$0F; TAY)" if exact_waveform_bound else "0..255" if extent == 256 else "absolute"})
    sound_records = []
    dynamic_graphics = []
    for pc, (_, text) in graph["code"].items():
        if text != "STA $69":
            continue
        p = pc - 6
        pattern = bytes(memory[p:pc + 2])
        if pattern[0] == 0xA9 and pattern[2:5] == b"\x85\x68\xA9" and pattern[6:] == b"\x85\x69":
            target = pattern[1] | pattern[5] << 8
            require(0x7D00 <= target < 0x80E8, "New indirect SFX source outside level")
            end = max(end, target + 9)
            sound_records.append(address_range(target, target + 9, "$402D/$42E9 reads Y=0..8"))
        else:
            # U $7DFC-$7E00 and Y $7F82-$7F88 copy engine-generated screen
            # pointer $61/$62 into $68/$69 for paired screen/colour access.
            require(pc in (0x7E00, 0x7F88), f"Unknown indirect source at {addr(pc)}")
            require(bytes(memory[pc - 2:pc + 2]) == b"\xA5\x62\x85\x69",
                    "Dynamic graphics source pattern changed")
            dynamic_graphics.append(addr(pc))
    require(0x7D98 <= end <= 0x80E8, "Retained module bound invalid")
    return end, {"indexed_and_absolute_windows": windows, "indirect_sound_records": sound_records,
                 "dynamic_graphics_pointer_sites": dynamic_graphics,
                 "indirect_graphics_scope": "Engine-generated screen/colour coordinates; no private tail selected",
                 "self_modification_scope": "Callback opcode toggles stay $7D66-$7D75; original private writes affect state/table slots, not new tail entry points"}


def main() -> int:
    script = Path(__file__).resolve()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=script.parents[2])
    parser.add_argument("--skip-music-trace", action="store_true",
                        help="Skip CPU-model equivalence; static stream proof still runs")
    arguments = parser.parse_args()
    root = arguments.root.resolve()
    output = Path(__file__).resolve().parents[1] / "generated"
    output.mkdir(parents=True, exist_ok=True)
    original_files = read_original_disk(root / "Space_Taxi_(Original).d64")
    for name, data in original_files.items():
        require((root / "D64" / name).read_bytes() == data, f"D64/{name} differs from original disk")
    memory = [0] * 65536
    for name, data in original_files.items():
        if name.startswith("taxi-") and "mod-" not in name and name != "taxi-loader.prg":
            origin = int.from_bytes(data[:2], "little")
            memory[origin:origin + len(data) - 2] = data[2:]
    main_roots = list(range(0x4000, 0x4033, 3)) + [0x4033, 0x5EBC]
    main_graph = reachable(memory, main_roots, 0x4000, 0x7530)
    require(not any(0x7227 <= p < 0x7530 for p in main_graph["code"]), "Main tail has code")
    require(not any(0x7227 <= p < 0x7530 for _, _, p, _ in main_graph["references"]),
            "Main tail has direct data references")
    require(main_graph["indirect"] == [(0x62B3, "JMP ($a000)", 0xA000)],
            "New indirect control flow invalidates main cleanup")
    original_main = original_files["taxi-cmd.prg"][2:]
    require(not any(0x70DA <= p < 0x7148 for p in main_graph["code"]), "Pre-variable listing has code")
    require(not any(p < 0x7148 and p + (256 if mode in ("abx", "aby") else 1) > 0x70DA
                    for _, _, p, mode in main_graph["references"]),
            "Pre-variable listing has an operand/window reference")
    cleaned_main = bytearray(original_main[:0x7227 - 0x4000])
    cleaned_main[0x70DA - 0x4000:0x7148 - 0x4000] = bytes(110)
    core = save_asset(output, "cleaned_taxi_cmd.bin", original_main,
                      bytes(cleaned_main), 0x4000)
    core["retained_ranges"] = [address_range(0x4000, 0x70DA,
        "All engine code and interleaved data retained"), address_range(0x7148, 0x7227,
        "Every initial variable, sprite-state array, player-state array and working table retained")]
    core["reclaimed_ranges"] = [address_range(0x70DA, 0x7148,
        "Unreferenced assembly-source listing before variables; entire indexed windows also exclude it"),
        address_range(0x7227, 0x7530,
        "Terminal assembly-source listing; no reachable instruction or operand refers here")]
    core["reclaimed_bytes"] = 887
    core["integration_candidates"] = [address_range(0x6F53, 0x704E,
        "Original fixed-part disk-loader and its names; reclaim only after new launcher removes all callers")]
    core["proof"] = {
        "root_addresses": [addr(p) for p in main_roots],
        "reachable_instructions": len(main_graph["code"]),
        "last_reachable_instruction": addr(max(main_graph["code"])),
        "false_xref": "$449F DCP $73A3,Y decodes oscillator-table data, not reachable code",
        "indexed_end_bound": "$7223,X is four-player award state. X=$7214 is bounded 0..3; last byte=$7226.",
        "engine_indirect_sources": "Fixed display buffers, original fixed assets, level screen/colour/name/metadata; none selects main tail",
    }
    original_music = original_files["taxi-music.prg"][2:]
    music = bytearray(len(original_music))
    for start, end in MUSIC_RETAINED:
        music[start - 0xC000:end - 0xC000] = original_music[start - 0xC000:end - 0xC000]
    music = bytes(music)
    music_graph = music_stream_graph(memory)
    music_player_graph = reachable(memory, [0xCB00, 0xCC00, 0xCF52], 0xCB00, 0xD000)
    require(max(p + n for p, (n, _) in music_player_graph["code"].items()) == 0xCFA5,
            "Music player extends beyond expected last IRQ operand")
    require(not music_player_graph["indirect"], "Indirect player code requires more analysis")
    music_result = save_asset(output, "cleaned_taxi_music.bin", original_music, music, 0xC000)
    music_result["retained_ranges"] = [address_range(start, end, reason) for (start, end), reason in zip(
        MUSIC_RETAINED, ["All nine music streams, preserving original addresses and relative calls",
                        "Song selector/directory, writable voice state, status, player, pitch tables and IRQ"])]
    music_result["reclaimed_ranges"] = [address_range(start, end, reason) for start, end, reason in [
        (0xC000, 0xC160, "Unselected duplicate/unused music stream and padding"),
        (0xC75B, 0xCB00, "RAM pattern following final reachable song byte"),
        (0xCFA5, 0xCFFF, "RAM pattern following final live IRQ JMP operand")]]
    music_result["reclaimed_bytes"] = sum(x["bytes"] for x in music_result["reclaimed_ranges"])
    music_result["static_stream_proof"] = music_graph
    if not arguments.skip_music_trace:
        print("Comparing original and cleaned music CPU-model traces...", flush=True)
        original_trace = music_semantic_trace(original_music)
        cleaned_trace = music_semantic_trace(music)
        require(original_trace == cleaned_trace, "Cleaned music semantics changed")
        music_result["cpu_model_equivalence"] = {"equal": True, "songs": original_trace,
            "scope": "Original 6502 selector/player; identical stream fetch values and per-field SID-register state. Native sound remains separate."}
    elif (output / "cleanup.json").is_file():
        previous_music = json.loads((output / "cleanup.json").read_text(encoding="utf-8"))["music"]
        if (previous_music.get("original_payload_sha256") == music_result["original_payload_sha256"]
                and previous_music.get("cleaned_payload_sha256") == music_result["cleaned_payload_sha256"]
                and "cpu_model_equivalence" in previous_music):
            music_result["cpu_model_equivalence"] = previous_music["cpu_model_equivalence"]
            music_result["trace_reused_for_identical_music_assets"] = True
    levels = []
    engine_tail_refs = [ref for ref in main_graph["references"] if 0x7D98 <= ref[2] < 0x80E8]
    require(not engine_tail_refs, "Engine directly references per-level private tail")
    for letter in "abcdefghijklmnopqrstuvwxy":
        name = f"taxi-mod-{letter}.prg"
        original = original_files[name][2:]
        require(len(original) == 3000, f"Unexpected module size {name}")
        level_memory = list(memory)
        level_memory[0x7530:0x80E8] = original
        callback_sites = list(range(0x7D66, 0x7D78, 3))
        require(all(level_memory[p] == 0x4C for p in callback_sites), "Callback stub no longer JMP")
        callbacks = [level_memory[p + 1] | level_memory[p + 2] << 8 for p in callback_sites]
        graph = reachable(level_memory, callback_sites, 0x7D00, 0x80E8)
        immediate_returns = all(level_memory[p] == 0x60 for p in callbacks)
        retained_end, tail_proof = conservative_module_end(level_memory, graph)
        if immediate_returns:
            require(retained_end == max(callbacks) + 1, "Simple callback tail bound changed")
        normalized = original[:1000] + bytes(v & 15 for v in original[1000:2000]) + original[2000:]
        cleaned = normalized[:retained_end - MODULE_ORIGIN]
        record = save_asset(output, f"cleaned_taxi_mod_{letter}.bin", original, cleaned, MODULE_ORIGIN)
        record.update({"letter": letter, "title": original[2120:2140].decode("ascii").strip(),
                       "callback_addresses": [addr(p) for p in callbacks],
                       "all_callbacks_immediate_rts": immediate_returns,
                       "tail_liveness_proof": tail_proof,
                       "retained_end_exclusive": addr(retained_end),
                       "retained_ranges": [address_range(MODULE_ORIGIN, retained_end,
                          "Screen, colour low nibbles, all metadata/JMP stubs/name/state and all potentially live private bytes")],
                       "reclaimed_ranges": [address_range(retained_end, 0x80E8,
                          "Beyond all reachable instructions, complete indexed windows, nine-byte indirect SFX records and engine reads")]
                          if retained_end < 0x80E8 else [],
                       "colour_normalization": {"bytes": 1000, "low_nibbles_equal": True,
                           "scope": "$7918-$7CFF copied to hardware colour RAM; full bytes never serve as game data"},
                       "qualification": "Conservative tail trim retains full 256-byte indexed windows and all reviewed indirect SFX records; native integrated callbacks remain a separate gate"})
        require(cleaned[:1000] == original[:1000], "Screen cells changed")
        require(cleaned[2000:] == original[2000:len(cleaned)], "Retained module code/data changed")
        if immediate_returns:
            require(not graph["references"] and not graph["external"] and not graph["indirect"],
                    "Immediate-return module unexpectedly accesses private data")
        levels.append(record)
    report = {"schema_version": 1, "source_provenance": "Original disk and its verified D64 exports only",
              "original_disk_sha256": ORIGINAL_DISK_HASH, "verified_original_prgs": len(original_files),
              "generator_sha256": sha(script.read_bytes()), "main": core, "music": music_result, "levels": levels,
              "raw_reclaimed_bytes": {"main": core["reclaimed_bytes"], "music": music_result["reclaimed_bytes"],
                  "six_immediate_return_modules": sum(x["removed_payload_bytes"] for x in levels if x["all_callbacks_immediate_rts"]),
                  "active_module_tails": sum(x["removed_payload_bytes"] for x in levels if not x["all_callbacks_immediate_rts"])},
              "remaining_gates": [
                  "Original variable initialization bytes interleaved with readable listing residue are retained.",
                  "Active modules retain entire 256-byte indexed windows; exact index bounds can recover more after native coverage.",
                  "Native all-level callback/gameplay comparison and original-vs-clean screen capture must qualify integrated build.",
                  "Music CPU-model equivalence establishes component semantics; native SID models and IRQ interaction require integrated tests."]}
    (output / "cleanup.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(levels) + 2} original-derived assets and {output / 'cleanup.json'}")
    print(f"Reclaimed main={core['reclaimed_bytes']}, music={music_result['reclaimed_bytes']}, six levels={report['raw_reclaimed_bytes']['six_immediate_return_modules']}, active tails={report['raw_reclaimed_bytes']['active_module_tails']}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
