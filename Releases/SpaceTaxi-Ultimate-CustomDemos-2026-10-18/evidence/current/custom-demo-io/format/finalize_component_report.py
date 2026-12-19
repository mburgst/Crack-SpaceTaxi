from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
names=['DEMO_IO_COMPONENT_REVIEW.json','DEMO_PLAYBACK_COMPONENT_REVIEW.json','DEMO_COLD_INSTALL_COMPONENT_REVIEW.json','FINAL_DALI_RECONSTRUCTION_REVIEW.json'];q={name:json.loads((OUT/name).read_text()) for name in names};assert all(r['status']=='passed' for r in q.values())
actual=sha(ROOT/'UltimateCustomDemos/build/SpaceTaxi-Ultimate.prg');assert q[names[-1]]['main_prg']['sha256']==actual
report=dict(status='passed',scope='97 py65 component cases; actual6502 Dali with explicit NMOSLAXzero-page support and bank-aware IO/RAM shadow mapping, plus declared KERNAL file stubs. Separate native VICE tests required.',case_count=sum(r['case_count'] for r in q.values()),receipts={name:dict(sha256=sha(OUT/name),case_count=r['case_count']) for name,r in q.items()},main_prg=q[names[-1]]['main_prg'],all_256_CIA_input_values_normalized=True,all_four_original_demo_streams_exactly_bounded=True,d011_live_raster_msb_zero_and_one_fixtures_preserve_original_compare252=True,original_only_format_receipt=dict(path='ORIGINAL_DEMO_FORMAT.json',sha256=sha(OUT/'ORIGINAL_DEMO_FORMAT.json')),limits=['No complete VIC/CIA hardware, timing or real IEC behavior is simulated by these component cases.','Native VICE game/file checks and reader qualification are separate reports.'])
assert report['case_count']==97
(OUT/'FORMAT_COMPONENT_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
text=f"""CUSTOM DEMO FORMAT / MEMORY / DEPACKER COMPONENT QUALIFICATION
18 October 2026

PASSED97 component cases for final03 rawPRG
SHA256{actual}.
These are py65 CPU components and explicit KERNAL stubs, not VICE media tests.

29 overlayI/O cases: minimum/maximum valid stream, all4 normalizedoriginal
seeds, empty/header/badheader/odd/illegalcontrol/badcount/overlong/noEOI and
serial/open/channel failures, successful/failed SAVE and four-file SCRATCH.
Explicit D011read-MSB0 andMSB1 cases preserve lower displaybits and program
the original compare252: D011 bit7 is live raster on read, not compare state.
It must be masked before restoring display state. D012FC is a declared model
compare fixture, not an assertion that native D012reads expose its latch.

16 originalengine playback/record cases: final-pair read-ahead and safe
exclusive-end dispatch, balanced original title return, normal input pass-
through, first record pair, full-buffer clamps and all256raw CIA input bytes
normalized to80 OR(raw AND1f) without changing meaningful joystick bits.
H/M/S/T builtins are bounded at0a50/0a2a/0a78/0b36, excluding their oddjunk.
An invalid helper module falls back toH's bound, also with balanced exit.

12 cold score/install cases: valid/missing/invalid/overlong score input,
device bounds and I/O errors. The cold read completes before cassette helper
copy; destination033c..03a8 is exact, scoreSAVE03b6..03fb remains untouched,
read writes never exceed09fd, and source installer0a00..0a7b stays intact.

40 actualDali cases: all39original-derived assets reconstruct exactly
(25cleaned3000byte levels,10sprite modules,4original demo payloads). Every
one of51packed chunks and live cassette helper code remains intact. Actual
8x46byte demo overlay staging0600..076f depacks to0400..05b5; after consuming
the compressed input, the overlay safely reuses0700..07f7 as ZP backup.
A complete staged valid-file read returns with bank,ZP,IRQ,display,sprite
enable,pointers and stack restored. Every Dali entry observed allRAMbank34.

The harness explicitly implements the depacker's NMOS LAXzero-page opcode
which stock py65 lacks. ROM calls are distinguished from RAM code at the
same Fxxx addresses; allRAMdepacker bytes are not treated as KERNAL calls.
Bank-aware IOshadow mapping keeps VICregister writes separate from packed
RAM behindD000, so the all51packed-chunk preservation assertion is physical
RAM-specific rather than a misleading plainRAM peripheral model.

JSON receipts bind exact artifacts. Native VICE media behavior, IRQ timing
and hardware qualification are outside this component report.
"""
(OUT/'FORMAT_COMPONENT_QUALIFICATION.txt').write_text(text,encoding='ascii')
print(json.dumps(dict(status='passed',cases=report['case_count'],sha256=sha(OUT/'FORMAT_COMPONENT_QUALIFICATION.json')),indent=2))
