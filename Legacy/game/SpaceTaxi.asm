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
/*
.const levelA = LoadBinary("../packed/level/taxi-mod-a.bin")
.const levelB = LoadBinary("../packed/level/taxi-mod-b.bin")
.const levelC = LoadBinary("../packed/level/taxi-mod-c.bin")
.const levelD = LoadBinary("../packed/level/taxi-mod-d.bin")
.const levelE = LoadBinary("../packed/level/taxi-mod-e.bin")
.const levelF = LoadBinary("../packed/level/taxi-mod-f.bin")
.const levelG = LoadBinary("../packed/level/taxi-mod-g.bin")
.const levelH = LoadBinary("../packed/level/taxi-mod-h.bin")
.const levelI = LoadBinary("../packed/level/taxi-mod-i.bin")
.const levelJ = LoadBinary("../packed/level/taxi-mod-j.bin")
.const levelK = LoadBinary("../packed/level/taxi-mod-k.bin")
.const levelL = LoadBinary("../packed/level/taxi-mod-l.bin")
.const levelM = LoadBinary("../packed/level/taxi-mod-m.bin")
.const levelN = LoadBinary("../packed/level/taxi-mod-n.bin")
.const levelO = LoadBinary("../packed/level/taxi-mod-o.bin")
.const levelP = LoadBinary("../packed/level/taxi-mod-p.bin")
.const levelQ = LoadBinary("../packed/level/taxi-mod-q.bin")
.const levelR = LoadBinary("../packed/level/taxi-mod-r.bin")
.const levelS = LoadBinary("../packed/level/taxi-mod-s.bin")
.const levelT = LoadBinary("../packed/level/taxi-mod-t.bin")
.const levelU = LoadBinary("../packed/level/taxi-mod-u.bin")
.const levelV = LoadBinary("../packed/level/taxi-mod-v.bin")
.const levelW = LoadBinary("../packed/level/taxi-mod-w.bin")
.const levelX = LoadBinary("../packed/level/taxi-mod-x.bin")
.const levelY = LoadBinary("../packed/level/taxi-mod-y.bin")
*/
/*
.const levelAb = LoadBinary("../splitted/packed/taxi-mod-a_TAXI_TRAINER.bin")              
.const levelAc = LoadBinary("../splitted/packed/taxi-mod-a_TAXI_TRAINER.col")                                          
.const levelAs = LoadBinary("../splitted/packed/taxi-mod-a_TAXI_TRAINER.scr")                                         
.const levelBb = LoadBinary("../splitted/packed/taxi-mod-b_ELECTROIDS.bin")                                            
.const levelBc = LoadBinary("../splitted/packed/taxi-mod-b_ELECTROIDS.col")                                            
.const levelBs = LoadBinary("../splitted/packed/taxi-mod-b_ELECTROIDS.scr")                                            
.const levelCb = LoadBinary("../splitted/packed/taxi-mod-c_CROSSFIRE.bin")                                             
.const levelCc = LoadBinary("../splitted/packed/taxi-mod-c_CROSSFIRE.col")                                            
.const levelCs = LoadBinary("../splitted/packed/taxi-mod-c_CROSSFIRE.scr")                                             
.const levelDb = LoadBinary("../splitted/packed/taxi-mod-d_TAXI_MAZE.bin")                                             
.const levelDc = LoadBinary("../splitted/packed/taxi-mod-d_TAXI_MAZE.col")                                             
.const levelDs = LoadBinary("../splitted/packed/taxi-mod-d_TAXI_MAZE.scr")                                             
.const levelEb = LoadBinary("../splitted/packed/taxi-mod-e_TAXI_PONG.bin")                                             
.const levelEc = LoadBinary("../splitted/packed/taxi-mod-e_TAXI_PONG.col")                                             
.const levelEs = LoadBinary("../splitted/packed/taxi-mod-e_TAXI_PONG.scr")                                             
.const levelFb = LoadBinary("../splitted/packed/taxi-mod-f_SHOOTING_STARS.bin")                                        
.const levelFc = LoadBinary("../splitted/packed/taxi-mod-f_SHOOTING_STARS.col")                                        
.const levelFs = LoadBinary("../splitted/packed/taxi-mod-f_SHOOTING_STARS.scr")                                        
.const levelGb = LoadBinary("../splitted/packed/taxi-mod-g_BLACK_HOLE.bin")                                            
.const levelGc = LoadBinary("../splitted/packed/taxi-mod-g_BLACK_HOLE.col")                                            
.const levelGs = LoadBinary("../splitted/packed/taxi-mod-g_BLACK_HOLE.scr")                                            
.const levelHb = LoadBinary("../splitted/packed/taxi-mod-h_LASERS.bin")                                                
.const levelHc = LoadBinary("../splitted/packed/taxi-mod-h_LASERS.col")                                                
.const levelHs = LoadBinary("../splitted/packed/taxi-mod-h_LASERS.scr")                                                
.const levelIb = LoadBinary("../splitted/packed/taxi-mod-i_SKY_SCRAPER.bin")                                           
.const levelIc = LoadBinary("../splitted/packed/taxi-mod-i_SKY_SCRAPER.col")                                           
.const levelIs = LoadBinary("../splitted/packed/taxi-mod-i_SKY_SCRAPER.scr")                                           
.const levelJb = LoadBinary("../splitted/packed/taxi-mod-j_THE_SWITCH.bin")                                            
.const levelJc = LoadBinary("../splitted/packed/taxi-mod-j_THE_SWITCH.col")                                            
.const levelJs = LoadBinary("../splitted/packed/taxi-mod-j_THE_SWITCH.scr")                                            
.const levelKb = LoadBinary("../splitted/packed/taxi-mod-k_INTERFERENCE.bin")                                          
.const levelKc = LoadBinary("../splitted/packed/taxi-mod-k_INTERFERENCE.col")                                          
.const levelKs = LoadBinary("../splitted/packed/taxi-mod-k_INTERFERENCE.scr")                                          
.const levelLb = LoadBinary("../splitted/packed/taxi-mod-l_MAGNETS.bin")                                               
.const levelLc = LoadBinary("../splitted/packed/taxi-mod-l_MAGNETS.col")                                               
.const levelLs = LoadBinary("../splitted/packed/taxi-mod-l_MAGNETS.scr")                                               
.const levelMb = LoadBinary("../splitted/packed/taxi-mod-m_PUZZLER.bin")                                               
.const levelMc = LoadBinary("../splitted/packed/taxi-mod-m_PUZZLER.col")                                               
.const levelMs = LoadBinary("../splitted/packed/taxi-mod-m_PUZZLER.scr")                                               
.const levelNb = LoadBinary("../splitted/packed/taxi-mod-n_SPACE_MINES.bin")                                           
.const levelNc = LoadBinary("../splitted/packed/taxi-mod-n_SPACE_MINES.col")                                           
.const levelNs = LoadBinary("../splitted/packed/taxi-mod-n_SPACE_MINES.scr")                                           
.const levelOb = LoadBinary("../splitted/packed/taxi-mod-o_THE_BEACH.bin")                                             
.const levelOc = LoadBinary("../splitted/packed/taxi-mod-o_THE_BEACH.col")                                             
.const levelOs = LoadBinary("../splitted/packed/taxi-mod-o_THE_BEACH.scr")                                             
.const levelPb = LoadBinary("../splitted/packed/taxi-mod-p_BLIZZARD.bin")                                              
.const levelPc = LoadBinary("../splitted/packed/taxi-mod-p_BLIZZARD.col")                                              
.const levelPs = LoadBinary("../splitted/packed/taxi-mod-p_BLIZZARD.scr")                                              
.const levelQb = LoadBinary("../splitted/packed/taxi-mod-q_SHORT_-N-_SWEET.bin")                                       
.const levelQc = LoadBinary("../splitted/packed/taxi-mod-q_SHORT_-N-_SWEET.col")                                       
.const levelQs = LoadBinary("../splitted/packed/taxi-mod-q_SHORT_-N-_SWEET.scr")                                       
.const levelRb = LoadBinary("../splitted/packed/taxi-mod-r_REBOUND.bin")                                               
.const levelRc = LoadBinary("../splitted/packed/taxi-mod-r_REBOUND.col")                                               
.const levelRs = LoadBinary("../splitted/packed/taxi-mod-r_REBOUND.scr")                                               
.const levelSb = LoadBinary("../splitted/packed/taxi-mod-s_FAST_BREAK.bin")                                            
.const levelSc = LoadBinary("../splitted/packed/taxi-mod-s_FAST_BREAK.col")                                            
.const levelSs = LoadBinary("../splitted/packed/taxi-mod-s_FAST_BREAK.scr")                                            
.const levelTb = LoadBinary("../splitted/packed/taxi-mod-t_ON_THE_MOVE.bin")                                           
.const levelTc = LoadBinary("../splitted/packed/taxi-mod-t_ON_THE_MOVE.col")                                           
.const levelTs = LoadBinary("../splitted/packed/taxi-mod-t_ON_THE_MOVE.scr")                                           
.const levelUb = LoadBinary("../splitted/packed/taxi-mod-u_SHIFT-O-RAMA.bin")                                          
.const levelUc = LoadBinary("../splitted/packed/taxi-mod-u_SHIFT-O-RAMA.col")                                          
.const levelUs = LoadBinary("../splitted/packed/taxi-mod-u_SHIFT-O-RAMA.scr")                                          
.const levelVb = LoadBinary("../splitted/packed/taxi-mod-v_TURBO-CHARGED_TAXI.bin")                                    
.const levelVc = LoadBinary("../splitted/packed/taxi-mod-v_TURBO-CHARGED_TAXI.col")                                    
.const levelVs = LoadBinary("../splitted/packed/taxi-mod-v_TURBO-CHARGED_TAXI.scr")                                    
.const levelWb = LoadBinary("../splitted/packed/taxi-mod-w_TELEPORTS.bin")                                             
.const levelWc = LoadBinary("../splitted/packed/taxi-mod-w_TELEPORTS.col")                                             
.const levelWs = LoadBinary("../splitted/packed/taxi-mod-w_TELEPORTS.scr")                                             
.const levelXb = LoadBinary("../splitted/packed/taxi-mod-x_BEANSTALK.bin")                                             
.const levelXc = LoadBinary("../splitted/packed/taxi-mod-x_BEANSTALK.col")                                             
.const levelXs = LoadBinary("../splitted/packed/taxi-mod-x_BEANSTALK.scr")                                             
.const levelYb = LoadBinary("../splitted/packed/taxi-mod-y_MYSTERY_SCREEN_!!!.bin")                                    
.const levelYc = LoadBinary("../splitted/packed/taxi-mod-y_MYSTERY_SCREEN_!!!.col")                                    
.const levelYs = LoadBinary("../splitted/packed/taxi-mod-y_MYSTERY_SCREEN_!!!.scr")                                    
*/
/*
.const levelAb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-a_TAXI_TRAINER.bin")              
.const levelAc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-a_TAXI_TRAINER_packed.col")                                          
.const levelAs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-a_TAXI_TRAINER.scr")                                         
.const levelBb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-b_ELECTROIDS.bin")                                            
.const levelBc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-b_ELECTROIDS_packed.col")                                            
.const levelBs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-b_ELECTROIDS.scr")                                            
.const levelCb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-c_CROSSFIRE.bin")                                             
.const levelCc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-c_CROSSFIRE_packed.col")                                            
.const levelCs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-c_CROSSFIRE.scr")                                             
.const levelDb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-d_TAXI_MAZE.bin")                                             
.const levelDc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-d_TAXI_MAZE_packed.col")                                             
.const levelDs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-d_TAXI_MAZE.scr")                                             
.const levelEb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-e_TAXI_PONG.bin")                                             
.const levelEc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-e_TAXI_PONG_packed.col")                                             
.const levelEs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-e_TAXI_PONG.scr")                                             
.const levelFb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-f_SHOOTING_STARS.bin")                                        
.const levelFc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-f_SHOOTING_STARS_packed.col")                                        
.const levelFs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-f_SHOOTING_STARS.scr")                                        
.const levelGb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-g_BLACK_HOLE.bin")                                            
.const levelGc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-g_BLACK_HOLE_packed.col")                                            
.const levelGs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-g_BLACK_HOLE.scr")                                            
.const levelHb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-h_LASERS.bin")                                                
.const levelHc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-h_LASERS_packed.col")                                                
.const levelHs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-h_LASERS.scr")                                                
.const levelIb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-i_SKY_SCRAPER.bin")                                           
.const levelIc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-i_SKY_SCRAPER_packed.col")                                           
.const levelIs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-i_SKY_SCRAPER.scr")                                           
.const levelJb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-j_THE_SWITCH.bin")                                            
.const levelJc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-j_THE_SWITCH_packed.col")                                            
.const levelJs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-j_THE_SWITCH.scr")                                            
.const levelKb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-k_INTERFERENCE.bin")                                          
.const levelKc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-k_INTERFERENCE_packed.col")                                          
.const levelKs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-k_INTERFERENCE.scr")                                          
.const levelLb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-l_MAGNETS.bin")                                               
.const levelLc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-l_MAGNETS_packed.col")                                               
.const levelLs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-l_MAGNETS.scr")                                               
.const levelMb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-m_PUZZLER.bin")                                               
.const levelMc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-m_PUZZLER_packed.col")                                               
.const levelMs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-m_PUZZLER.scr")                                               
.const levelNb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-n_SPACE_MINES.bin")                                           
.const levelNc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-n_SPACE_MINES_packed.col")                                           
.const levelNs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-n_SPACE_MINES.scr")                                           
.const levelOb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-o_THE_BEACH.bin")                                             
.const levelOc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-o_THE_BEACH_packed.col")                                             
.const levelOs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-o_THE_BEACH.scr")                                             
.const levelPb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-p_BLIZZARD.bin")                                              
.const levelPc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-p_BLIZZARD_packed.col")                                              
.const levelPs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-p_BLIZZARD.scr")                                              
.const levelQb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-q_SHORT_-N-_SWEET.bin")                                       
.const levelQc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-q_SHORT_-N-_SWEET_packed.col")                                       
.const levelQs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-q_SHORT_-N-_SWEET.scr")                                       
.const levelRb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-r_REBOUND.bin")                                               
.const levelRc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-r_REBOUND_packed.col")                                               
.const levelRs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-r_REBOUND.scr")                                               
.const levelSb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-s_FAST_BREAK.bin")                                            
.const levelSc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-s_FAST_BREAK_packed.col")                                            
.const levelSs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-s_FAST_BREAK.scr")                                            
.const levelTb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-t_ON_THE_MOVE.bin")                                           
.const levelTc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-t_ON_THE_MOVE_packed.col")                                           
.const levelTs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-t_ON_THE_MOVE.scr")                                           
.const levelUb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-u_SHIFT-O-RAMA.bin")                                          
.const levelUc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-u_SHIFT-O-RAMA_packed.col")                                          
.const levelUs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-u_SHIFT-O-RAMA.scr")                                          
.const levelVb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-v_TURBO-CHARGED_TAXI.bin")                                    
.const levelVc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-v_TURBO-CHARGED_TAXI_packed.col")                                    
.const levelVs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-v_TURBO-CHARGED_TAXI.scr")                                    
.const levelWb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-w_TELEPORTS.bin")                                             
.const levelWc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-w_TELEPORTS_packed.col")                                             
.const levelWs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-w_TELEPORTS.scr")                                             
.const levelXb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-x_BEANSTALK.bin")                                             
.const levelXc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-x_BEANSTALK_packed.col")                                             
.const levelXs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-x_BEANSTALK.scr")                                             
.const levelYb = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-y_MYSTERY_SCREEN_!!!.bin")                                    
.const levelYc = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-y_MYSTERY_SCREEN_!!!.col")                                    
.const levelYs = LoadBinary("../n0s/levels/splitted/packed/taxi-mod-y_MYSTERY_SCREEN_!!!.scr")                                    
*/
.const levelA = LoadBinary("../n0s/levels/packed/level/taxi-mod-a.bin")
.const levelB = LoadBinary("../n0s/levels/packed/level/taxi-mod-b.bin")
.const levelC = LoadBinary("../n0s/levels/packed/level/taxi-mod-c.bin")
.const levelD = LoadBinary("../n0s/levels/packed/level/taxi-mod-d.bin")
.const levelE = LoadBinary("../n0s/levels/packed/level/taxi-mod-e.bin")
.const levelF = LoadBinary("../n0s/levels/packed/level/taxi-mod-f.bin")
.const levelG = LoadBinary("../n0s/levels/packed/level/taxi-mod-g.bin")
.const levelH = LoadBinary("../n0s/levels/packed/level/taxi-mod-h.bin")
.const levelI = LoadBinary("../n0s/levels/packed/level/taxi-mod-i.bin")
.const levelJ = LoadBinary("../n0s/levels/packed/level/taxi-mod-j.bin")
.const levelK = LoadBinary("../n0s/levels/packed/level/taxi-mod-k.bin")
.const levelL = LoadBinary("../n0s/levels/packed/level/taxi-mod-l.bin")
.const levelM = LoadBinary("../n0s/levels/packed/level/taxi-mod-m.bin")
.const levelN = LoadBinary("../n0s/levels/packed/level/taxi-mod-n.bin")
.const levelO = LoadBinary("../n0s/levels/packed/level/taxi-mod-o.bin")
.const levelP = LoadBinary("../n0s/levels/packed/level/taxi-mod-p.bin")
.const levelQ = LoadBinary("../n0s/levels/packed/level/taxi-mod-q.bin")
.const levelR = LoadBinary("../n0s/levels/packed/level/taxi-mod-r.bin")
.const levelS = LoadBinary("../n0s/levels/packed/level/taxi-mod-s.bin")
.const levelT = LoadBinary("../n0s/levels/packed/level/taxi-mod-t.bin")
.const levelU = LoadBinary("../n0s/levels/packed/level/taxi-mod-u.bin")
.const levelV = LoadBinary("../n0s/levels/packed/level/taxi-mod-v.bin")
.const levelW = LoadBinary("../n0s/levels/packed/level/taxi-mod-w.bin")
.const levelX = LoadBinary("../n0s/levels/packed/level/taxi-mod-x.bin")
.const levelY = LoadBinary("../n0s/levels/packed/level/taxi-mod-y.bin")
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
                                        .pc = $1100 "Sprites"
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
                                        .pc = $c000 "Music"
Music:

.fill music.getSize(), music.get(i)
//----------------------------------------------------------
                                        .pc = $8100 "Level Screens"
                                        .memblock "Level Screen A"
LevelAs:
.fill levelAs.getSize(), levelAs.get(i)
//--------------
                                        .memblock "Level Screen B"
LevelBs:
.fill levelBs.getSize(), levelBs.get(i)
//--------------
                                        .memblock "Level Screen C"
LevelCs:
.fill levelCs.getSize(), levelCs.get(i)
//--------------
                                        .memblock "Level Screen D"
LevelDs:
.fill levelDs.getSize(), levelDs.get(i)
//--------------
                                        .memblock "Level Screen E"
LevelEs:
.fill levelEs.getSize(), levelEs.get(i)
//--------------
                                        .memblock "Level Screen F"
LevelFs:
.fill levelFs.getSize(), levelFs.get(i)
//--------------
                                        .memblock "Level Screen G"
LevelGs:
.fill levelGs.getSize(), levelGs.get(i)
//--------------
                                        .memblock "Level Screen H"
LevelHs:
.fill levelHs.getSize(), levelHs.get(i)
//--------------
                                        .memblock "Level Screen I"
LevelIs:
.fill levelIs.getSize(), levelIs.get(i)
//--------------
                                        .memblock "Level Screen J"
LevelJs:
.fill levelJs.getSize(), levelJs.get(i)
//--------------
                                        .memblock "Level Screen K"
LevelKs:
.fill levelKs.getSize(), levelKs.get(i)
//--------------
                                        .memblock "Level Screen L"
LevelLs:
.fill levelLs.getSize(), levelLs.get(i)
//--------------
                                        .memblock "Level Screen M"
LevelMs:
.fill levelMs.getSize(), levelMs.get(i)
//--------------
                                        .memblock "Level Screen N"
LevelNs:
.fill levelNs.getSize(), levelNs.get(i)
//--------------
                                        .memblock "Level Screen O"
LevelOs:
.fill levelOs.getSize(), levelOs.get(i)
//--------------
                                        .memblock "Level Screen P"
LevelPs:
.fill levelPs.getSize(), levelPs.get(i)
//--------------
                                        .memblock "Level Screen Q"
LevelQs:
.fill levelQs.getSize(), levelQs.get(i)
//--------------
                                        .memblock "Level Screen R"
LevelRs:
.fill levelRs.getSize(), levelRs.get(i)
//--------------
                                        .memblock "Level Screen S"
LevelSs:
.fill levelSs.getSize(), levelSs.get(i)
//--------------
                                        .memblock "Level Screen T"
LevelTs:
.fill levelTs.getSize(), levelTs.get(i)
//--------------
                                        .memblock "Level Screen U"
LevelUs:
.fill levelUs.getSize(), levelUs.get(i)
//--------------
                                        .memblock "Level Screen V"
LevelVs:
.fill levelVs.getSize(), levelVs.get(i)
//--------------
                                        .memblock "Level Screen W"
LevelWs:
.fill levelWs.getSize(), levelWs.get(i)
//--------------
                                        .memblock "Level Screen X"
LevelXs:
.fill levelXs.getSize(), levelXs.get(i)
//--------------
                                        .memblock "Level Screen Y"
LevelYs:
.fill levelYs.getSize(), levelYs.get(i)
//----------------------------------------------------------
                                        .pc = $d000 "Level Colorrams"
                                        .memblock "Level Colorrams A"
LevelAc:
.fill levelAc.getSize(), levelAc.get(i)
//--------------
                                        .memblock "Level Colorrams B"
LevelBc:
.fill levelBc.getSize(), levelBc.get(i)
//--------------
                                        .memblock "Level Colorrams C"
LevelCc:
.fill levelCc.getSize(), levelCc.get(i)
//--------------
                                        .memblock "Level Colorrams D"
LevelDc:
.fill levelDc.getSize(), levelDc.get(i)
//--------------
                                        .memblock "Level Colorrams E"
LevelEc:
.fill levelEc.getSize(), levelEc.get(i)
//--------------
                                        .memblock "Level Colorrams F"
LevelFc:
.fill levelFc.getSize(), levelFc.get(i)
//--------------
                                        .memblock "Level Colorrams G"
LevelGc:
.fill levelGc.getSize(), levelGc.get(i)
//--------------
                                        .memblock "Level Colorrams H"
LevelHc:
.fill levelHc.getSize(), levelHc.get(i)
//--------------
                                        .memblock "Level Colorrams I"
LevelIc:
.fill levelIc.getSize(), levelIc.get(i)
//--------------
                                        .memblock "Level Colorrams J"
LevelJc:
.fill levelJc.getSize(), levelJc.get(i)
//--------------
                                        .memblock "Level Colorrams K"
LevelKc:
.fill levelKc.getSize(), levelKc.get(i)
//--------------
                                        .memblock "Level Colorrams L"
LevelLc:
.fill levelLc.getSize(), levelLc.get(i)
//--------------
                                        .memblock "Level Colorrams M"
LevelMc:
.fill levelMc.getSize(), levelMc.get(i)
//--------------
                                        .memblock "Level Colorrams N"
LevelNc:
.fill levelNc.getSize(), levelNc.get(i)
//--------------
                                        .memblock "Level Colorrams O"
LevelOc:
.fill levelOc.getSize(), levelOc.get(i)
//--------------
                                        .memblock "Level Colorrams P"
LevelPc:
.fill levelPc.getSize(), levelPc.get(i)
//--------------
                                        .memblock "Level Colorrams Q"
LevelQc:
.fill levelQc.getSize(), levelQc.get(i)
//--------------
                                        .memblock "Level Colorrams R"
LevelRc:
.fill levelRc.getSize(), levelRc.get(i)
//--------------
                                        .memblock "Level Colorrams S"
LevelSc:
.fill levelSc.getSize(), levelSc.get(i)
//--------------
                                        .memblock "Level Colorrams T"
LevelTc:
.fill levelTc.getSize(), levelTc.get(i)
//--------------
                                        .memblock "Level Colorrams U"
LevelUc:
.fill levelUc.getSize(), levelUc.get(i)
//--------------
                                        .memblock "Level Colorrams V"
LevelVc:
.fill levelVc.getSize(), levelVc.get(i)
//--------------
                                        .memblock "Level Colorrams W"
LevelWc:
.fill levelWc.getSize(), levelWc.get(i)
//--------------
                                        .memblock "Level Colorrams X"
LevelXc:
.fill levelXc.getSize(), levelXc.get(i)
//--------------
                                        .memblock "Level Colorrams Y"
LevelYc:
.fill levelYc.getSize(), levelYc.get(i)
//----------------------------------------------------------
                                        .pc = $e300 "Level Custom"
                                        .memblock "Level Custom A"
LevelAb:
.fill levelAb.getSize(), levelAb.get(i)
//--------------
                                        .memblock "Level Custom B"
LevelBb:
.fill levelBb.getSize(), levelBb.get(i)
//--------------
                                        .memblock "Level Custom C"
LevelCb:
.fill levelCb.getSize(), levelCb.get(i)
//--------------
                                        .memblock "Level Custom D"
LevelDb:
.fill levelDb.getSize(), levelDb.get(i)
//--------------
                                        .memblock "Level Custom E"
LevelEb:
.fill levelEb.getSize(), levelEb.get(i)
//--------------
                                        .memblock "Level Custom F"
LevelFb:
.fill levelFb.getSize(), levelFb.get(i)
//--------------
                                        .memblock "Level Custom G"
LevelGb:
.fill levelGb.getSize(), levelGb.get(i)
//--------------
                                        .memblock "Level Custom H"
LevelHb:
.fill levelHb.getSize(), levelHb.get(i)
//--------------
                                        .memblock "Level Custom I"
LevelIb:
.fill levelIb.getSize(), levelIb.get(i)
//--------------
                                        .memblock "Level Custom J"
LevelJb:
.fill levelJb.getSize(), levelJb.get(i)
//--------------
                                        .memblock "Level Custom K"
LevelKb:
.fill levelKb.getSize(), levelKb.get(i)
//--------------
                                        .memblock "Level Custom L"
LevelLb:
.fill levelLb.getSize(), levelLb.get(i)
//--------------
                                        .memblock "Level Custom M"
LevelMb:
.fill levelMb.getSize(), levelMb.get(i)
//--------------
                                        .memblock "Level Custom N"
LevelNb:
.fill levelNb.getSize(), levelNb.get(i)
//--------------
                                        .memblock "Level Custom O"
LevelOb:
.fill levelOb.getSize(), levelOb.get(i)
//--------------
                                        .memblock "Level Custom P"
LevelPb:
.fill levelPb.getSize(), levelPb.get(i)
//--------------
                                        .memblock "Level Custom Q"
LevelQb:
.fill levelQb.getSize(), levelQb.get(i)
//--------------
                                        .memblock "Level Custom R"
LevelRb:
.fill levelRb.getSize(), levelRb.get(i)
//--------------
                                        .memblock "Level Custom S"
LevelSb:
.fill levelSb.getSize(), levelSb.get(i)
//--------------
                                        .memblock "Level Custom T"
LevelTb:
.fill levelTb.getSize(), levelTb.get(i)
//--------------
                                        .memblock "Level Custom U"
LevelUb:
.fill levelUb.getSize(), levelUb.get(i)
//--------------
                                        .memblock "Level Custom V"
LevelVb:
.fill levelVb.getSize(), levelVb.get(i)
//--------------
                                        .memblock "Level Custom W"
LevelWb:
.fill levelWb.getSize(), levelWb.get(i)
//--------------
                                        .memblock "Level Custom X"
LevelXb:
.fill levelXb.getSize(), levelXb.get(i)
//--------------
                                        .memblock "Level Custom Y"
LevelYb:
.fill levelYb.getSize(), levelYb.get(i)
//----------------------------------------------------------
//----------------------------------------------------------
