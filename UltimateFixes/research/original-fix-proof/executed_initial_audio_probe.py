"""Original-only native audio cases with real silent PCM and hash-bound fixtures."""
from pathlib import Path
import json,struct,hashlib,wave,math,traceback
from audio_backend_probe import AudioVice
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()

def resource(v,name):
    name=name.encode('ascii');data=v.request(0x51,bytes([len(name)])+name)
    return int.from_bytes(data[2:],'little') if data[0]==1 else data[2:].decode('utf8')

def delay(v,count=6):
    # Synthetic caller-only delay at $0200; original game code/assets are unedited.
    code=bytes([0x08,0x78,0xa9,count,0x85,0xfb,0xa2,0,0xa0,0,0x88,0xd0,0xfd,0xca,0xd0,0xf8,0xc6,0xfb,0xd0,0xf2,0x28,0x60])
    v.write(0x0200,code);v.call(0x0200,timeout=90)

def metric(values):
    if not values:return {'samples':0,'peak':0,'rms':0,'maximum_step':0}
    return {'samples':len(values),'peak':max(abs(x) for x in values),
            'rms':math.sqrt(sum(x*x for x in values)/len(values)),
            'maximum_step':max(abs(b-a) for a,b in zip(values,values[1:]))}

def main():
    baseline=ROOT/'SourceBaseline/build/SpaceTaxi-original-baseline.prg'
    raw=baseline.read_bytes();start=int.from_bytes(raw[:2],'little')
    original=(ROOT/'D64/taxi-cmd.prg').read_bytes()
    assert sha(original)=='8c3e6d225e25a28114fadf06cd67f9f56ad0851a3288b06c24126df345a86398'
    assert raw[2+0x4000-start:2+0x7530-start]==original[2:]
    folder=HERE/'original-audio';folder.mkdir(exist_ok=True)
    report={'status':'running','original_engine_sha256':sha(original),'baseline_sha256':sha(raw),
            'script_sha256':sha(Path(__file__).read_bytes()),'cases':[],
            'scope':'Original byte-exact code/assets; synthetic callers and bounded delays; prototype is scratch only.',
            'limitations':['Emulated reSID6581/8580 evidence, not physical SID proof.',
              'Reset prototype is evaluated independently, not copied from a reference release.',
              'PCM amplitudes alone do not establish speech intelligibility.']}
    for model in [0,1]:
        for kind in ['reset-original','reset-no-volume-dip','speech-0','speech-4']:
            name=str(6581 if model==0 else 8580)+'-'+kind
            output=folder/(name+'.wav')
            row={'case':kind,'model':model,'status':'running','wav':output.name}
            report['cases'].append(row)
            try:
                with AudioVice(folder/(name+'.log'),output,model) as v:
                    v.resume_until(0xa474,timeout=90)
                    v.write(start,raw[2:],'ram')
                    row['sid_engine']=resource(v,'SidEngine');row['sid_model']=resource(v,'SidModel')
                    assert row['sid_engine']==1 and row['sid_model']==model
                    v.call(0x4092,timeout=90)
                    delay(v)
                    row['event_start_pcm_frame_lower_bound']=max(0,(output.stat().st_size-44)//2-2048)
                    if kind=='reset-no-volume-dip':
                        # Index5..28 with baseD3FB clearsD400..D417, keeping finalX1D.
                        # Only the original writable SID register reset is changed.
                        for address,value in [(0x40a0,5),(0x40a2,0x18),(0x40a4,0xfb),(0x40a5,0xd3)]:
                            v.write(address,bytes([value]))
                        row['scratch_patch']={'40A0':5,'40A2':24,'40A4':251,'40A5':211}
                    if kind.startswith('reset-'):
                        v.call(0x4092,timeout=90)
                        returned=v.registers()
                        row['returned_registers']=returned
                        assert (returned['A'],returned['X'],returned['Y'])==(15,29,0)
                    else:
                        v.set_registers(A=int(kind.split('-')[1]))
                        v.call(0x9802,timeout=90)
                        row['returned_registers']=v.registers()
                    delay(v)
                    row['vice_command_line']=v.command_line
                data=output.read_bytes()
                with wave.open(str(output),'rb') as w:
                    frames=w.getnframes();channels=w.getnchannels();width=w.getsampwidth();rate=w.getframerate()
                    pcm=w.readframes(frames)
                assert frames>44100 and channels==1 and width==2 and rate==44100
                values=struct.unpack('<'+'h'*(len(pcm)//2),pcm)
                lower=row['event_start_pcm_frame_lower_bound']
                row.update(status='passed',frames=frames,channels=channels,sample_width=width,rate=rate,
                           bytes=len(data),sha256=sha(data),whole=metric(values),event_and_tail=metric(values[lower:]))
                print(name,'PASS',row['event_and_tail'],flush=True)
            except Exception as e:
                row.update(status='failed',error=str(e),traceback=traceback.format_exc())
                print(name,'FAIL',str(e),flush=True)
            (folder/'qualification.json').write_text(json.dumps(report,indent=2))
    report['status']='passed' if all(x['status']=='passed' for x in report['cases']) else 'failed'
    assert sha(baseline.read_bytes())==report['baseline_sha256']
    assert sha(Path(__file__).read_bytes())==report['script_sha256']
    (folder/'qualification.json').write_text(json.dumps(report,indent=2))
    raise SystemExit(0 if report['status']=='passed' else 1)
if __name__=='__main__':main()
