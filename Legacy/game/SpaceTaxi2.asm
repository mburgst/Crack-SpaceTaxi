//----------------------------------------------------------
//----------------------------------------------------------
/*
    Level Structure:

    $0000 - $03e9   Screen
    $03ea - $07d0   Colorram 
    $07d1 - $0bb9   Custom Code?!

*/
//----------------------------------------------------------
.var brkFile = createFile("breakpoints.txt")
.macro break() {
    .eval brkFile.writeln("break" + toHexString(*))
}
//----------------------------------------------------------
.const screen = $0400

.const gameStart = $5ebc
//----------------------------------------------------------
.const char = LoadBinary("taxi-char.prg", BF_C64FILE)
.const cmd = LoadBinary("taxi-cmd.prg", BF_C64FILE)
.const end = LoadBinary("taxi-end.prg", BF_C64FILE)
.const inst = LoadBinary("taxi-inst.prg", BF_C64FILE)
.const music = LoadBinary("taxi-music.prg", BF_C64FILE)
.const spri = LoadBinary("taxi-spri.prg", BF_C64FILE)
.const title = LoadBinary("taxi-title.prg", BF_C64FILE)
.const voc = LoadBinary("taxi-voc.prg", BF_C64FILE)
.const voice = LoadBinary("taxi-voice.prg", BF_C64FILE)
//----------------------------------------------------------
.const demoH = LoadBinary("../packed/demo-h.bin")
.const demoM = LoadBinary("../packed/demo-m.bin")
.const demoS = LoadBinary("../packed/demo-s.bin")
.const demoT = LoadBinary("../packed/demo-t.bin")
//--------------
.const levelPath = "../n0s/levels/packed/";

.const levelA = LoadBinary("../n0s/levels/packed/taxi-mod-a.bin")
.const levelB = LoadBinary("../n0s/levels/packed/taxi-mod-b.bin")
.const levelC = LoadBinary("../n0s/levels/packed/taxi-mod-c.bin")
.const levelD = LoadBinary("../n0s/levels/packed/taxi-mod-d.bin")
.const levelE = LoadBinary("../n0s/levels/packed/taxi-mod-e.bin")
.const levelF = LoadBinary("../n0s/levels/packed/taxi-mod-f.bin")
.const levelG = LoadBinary("../n0s/levels/packed/taxi-mod-g.bin")
.const levelH = LoadBinary("../n0s/levels/packed/taxi-mod-h.bin")
.const levelI = LoadBinary("../n0s/levels/packed/taxi-mod-i.bin")
.const levelJ = LoadBinary("../n0s/levels/packed/taxi-mod-j.bin")
.const levelK = LoadBinary("../n0s/levels/packed/taxi-mod-k.bin")
.const levelL = LoadBinary("../n0s/levels/packed/taxi-mod-l.bin")
.const levelM = LoadBinary("../n0s/levels/packed/taxi-mod-m.bin")
.const levelN = LoadBinary("../n0s/levels/packed/taxi-mod-n.bin")
.const levelO = LoadBinary("../n0s/levels/packed/taxi-mod-o.bin")
.const levelP = LoadBinary("../n0s/levels/packed/taxi-mod-p.bin")
.const levelQ = LoadBinary("../n0s/levels/packed/taxi-mod-q.bin")
.const levelR = LoadBinary("../n0s/levels/packed/taxi-mod-r.bin")
.const levelS = LoadBinary("../n0s/levels/packed/taxi-mod-s.bin")
.const levelT = LoadBinary("../n0s/levels/packed/taxi-mod-t.bin")
.const levelU = LoadBinary("../n0s/levels/packed/taxi-mod-u.bin")
.const levelV = LoadBinary("../n0s/levels/packed/taxi-mod-v.bin")
.const levelW = LoadBinary("../n0s/levels/packed/taxi-mod-w.bin")
.const levelX = LoadBinary("../n0s/levels/packed/taxi-mod-x.bin")
.const levelY = LoadBinary("../n0s/levels/packed/taxi-mod-y.bin")
.const levelZ = LoadBinary("../n0s/levels/packed/taxi-mod-z.bin")
//--------------
.const spritesC = LoadBinary("../packed/sprites-c.bin")
.const spritesE = LoadBinary("../packed/sprites-e.bin")
.const spritesF = LoadBinary("../packed/sprites-f.bin")
.const spritesG = LoadBinary("../packed/sprites-g.bin")
.const spritesK = LoadBinary("../packed/sprites-k.bin")
.const spritesM = LoadBinary("../packed/sprites-m.bin")
.const spritesP = LoadBinary("../packed/sprites-p.bin")
.const spritesR = LoadBinary("../packed/sprites-r.bin")
.const spritesW = LoadBinary("../packed/sprites-w.bin")
.const spritesY = LoadBinary("../packed/sprites-y.bin")
//----------------------------------------------------------
/*
                                        .pc = $0200 "Dali Depacker"
Depacker:
#import "dzx0_dali_kickassembler.asm"
*/
//----------------------------------------------------------
										.pc = $0801 "Basic Upstart"
										BasicUpstart2(gameStart)
//----------------------------------------------------------
                                        .pc = $0902 "Demo"
Demo:

.fill 567, $00
//----------------------------------------------------------
                                        .pc = $0c00 "Demos"
                                        .memblock "Demo H"
DemoH:
.fill demoH.getSize(), demoH.get(i)
//--------------
                                        .memblock "Demo M"
DemoM:
.fill demoM.getSize(), demoM.get(i)
//--------------
                                        .memblock "Demo S"
DemoS:
.fill demoS.getSize(), demoS.get(i)
//--------------
                                        .memblock "Demo T"
DemoT:
.fill demoT.getSize(), demoT.get(i)
//----------------------------------------------------------
                                        //.pc = $1100 "Sprites"
                                        .align $100
                                        .memblock "Sprites C"
SpritesC:
.fill spritesC.getSize(), spritesC.get(i)
//--------------
                                        .memblock "Sprites E"
SpritesE:
.fill spritesE.getSize(), spritesE.get(i)
//--------------
                                        .memblock "Sprites F"
SpritesF:
.fill spritesF.getSize(), spritesF.get(i)
//--------------
                                        .memblock "Sprites G"
SpritesG:
.fill spritesG.getSize(), spritesG.get(i)
//--------------
                                        .memblock "Sprites K"
SpritesK:
.fill spritesK.getSize(), spritesK.get(i)
//--------------
                                        .memblock "Sprites M"
SpritesM:
.fill spritesM.getSize(), spritesM.get(i)
//--------------
                                        .memblock "Sprites P"
SpritesP:
.fill spritesP.getSize(), spritesP.get(i)
//--------------
                                        .memblock "Sprites R"
SpritesR:
.fill spritesR.getSize(), spritesR.get(i)
//--------------
                                        .memblock "Sprites W"
SpritesW:
.fill spritesW.getSize(), spritesW.get(i)
//--------------
                                        .memblock "Sprites Y"
SpritesY:
.fill spritesY.getSize(), spritesY.get(i)
//----------------------------------------------------------
                                        .pc = $1770 "End"
End:

.fill end.getSize(), end.get(i)
//----------------------------------------------------------
                                        .pc = $2000 "Sprites"
Sprites:

.fill 962, $00
//----------------------------------------------------------
                                        .pc = $2800 "Char"
Char:

.fill char.getSize(), char.get(i)
//----------------------------------------------------------
                                        .pc = $3000 "Spri"
Spri:

.fill spri.getSize(), spri.get(i)
//----------------------------------------------------------
                                        .pc = $3c00 "Inst"
Inst:

.fill inst.getSize(), inst.get(i)
//----------------------------------------------------------
                                        .pc = $4000 "Cmd"
Cmd:

.fill cmd.getSize(), cmd.get(i)
//----------------------------------------------------------
                                        .pc = $7530 "Level"
Level:

.fill 3000, $00
//----------------------------------------------------------
                                        .align $100
                                        .memblock "Level A"
LevelA:
.fill levelA.getSize(), levelA.get(i)
//--------------
                                        .memblock "Level B"
LevelB:
.fill levelB.getSize(), levelB.get(i)
//--------------
                                        .memblock "Level C"
LevelC:
.fill levelC.getSize(), levelC.get(i)
//--------------
                                        .memblock "Level D"
LevelD:
.fill levelD.getSize(), levelD.get(i)
//--------------
                                        .memblock "Level E"
LevelE:
.fill levelE.getSize(), levelE.get(i)
//--------------
                                        .memblock "Level F"
LevelF:
.fill levelF.getSize(), levelF.get(i)
//----------------------------------------------------------
                                        .pc = $9024 "Title"
Title:

.fill title.getSize(), title.get(i)
//----------------------------------------------------------
                                        .pc = $9800 "Voice"
Voice:

.fill voice.getSize(), voice.get(i)
//----------------------------------------------------------
                                        .pc = $9b00 "Voc"
Voc:

.fill voc.getSize(), voc.get(i)
//----------------------------------------------------------
                                        .align $100
                                        .memblock "Level G"
LevelG:
.fill levelG.getSize(), levelG.get(i)
//--------------
                                        .memblock "Level H"
LevelH:
.fill levelH.getSize(), levelH.get(i)
//----------------------------------------------------------
                                        .pc = $c000 "Music"
Music:

.fill music.getSize(), music.get(i)
//----------------------------------------------------------
                                        .align $100
                                        .memblock "Level I"
LevelI:
.fill levelI.getSize(), levelI.get(i)
//--------------
                                        .memblock "Level J"
LevelJ:
.fill levelJ.getSize(), levelJ.get(i)
//--------------
                                        .memblock "Level K"
LevelK:
.fill levelK.getSize(), levelK.get(i)
//--------------
                                        .memblock "Level L"
LevelL:
.fill levelL.getSize(), levelL.get(i)
//--------------
                                        .memblock "Level M"
LevelM:
.fill levelM.getSize(), levelM.get(i)
//--------------
                                        .memblock "Level N"
LevelN:
.fill levelN.getSize(), levelN.get(i)
//--------------
                                        .memblock "Level O"
LevelO:
.fill levelO.getSize(), levelO.get(i)
//--------------
                                        .memblock "Level P"
LevelP:
.fill levelP.getSize(), levelP.get(i)
//--------------
                                        .memblock "Level Q"
LevelQ:
.fill levelQ.getSize(), levelQ.get(i)
//--------------
                                        .memblock "Level R"
LevelR:
.fill levelR.getSize(), levelR.get(i)
//--------------
                                        .memblock "Level S"
LevelS:
.fill levelS.getSize(), levelS.get(i)
//--------------
                                        .memblock "Level T"
LevelT:
.fill levelT.getSize(), levelT.get(i)
//--------------
                                        .memblock "Level U"
LevelU:
.fill levelU.getSize(), levelU.get(i)
//--------------
                                        .memblock "Level V"
LevelV:
.fill levelV.getSize(), levelV.get(i)
//--------------
                                        .memblock "Level W"
LevelW:
.fill levelW.getSize(), levelW.get(i)
//--------------
                                        .memblock "Level X"
LevelX:
.fill levelX.getSize(), levelX.get(i)
//--------------
                                        .memblock "Level Y"
LevelY:
.fill levelY.getSize(), levelY.get(i)
//--------------
                                        .memblock "Level Z"
LevelZ:
.fill levelZ.getSize(), levelZ.get(i)
//----------------------------------------------------------
//----------------------------------------------------------
