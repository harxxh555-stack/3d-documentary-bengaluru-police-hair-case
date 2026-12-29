"""re-listen to the tightened voice: words + times next to the caption times"""
import sys; from faster_whisper import WhisperModel
import soundfile as sf
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
for a in sys.argv[1:]:
    p,o=a.split(':'); o=float(o)
    seg,_=m.transcribe(sf.read(p,dtype='float32')[0],language='hi',word_timestamps=True,beam_size=1,temperature=0,condition_on_previous_text=False,max_new_tokens=90)
    for s in seg: print(' '.join('%s@%.2f'%(w.word.strip(),w.start+o) for w in s.words),flush=True)
