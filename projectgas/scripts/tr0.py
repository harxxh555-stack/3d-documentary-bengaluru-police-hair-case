import soundfile as sf
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectgas/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
seg,_=m.transcribe(A,language='hi',word_timestamps=True,beam_size=3,condition_on_previous_text=False,temperature=0)
for s in seg: print('%.2f-%.2f'%(s.start,s.end),' '.join('%s@%.2f'%(w.word.strip(),w.start) for w in s.words),flush=True)
