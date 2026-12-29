import soundfile as sf
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectpedal/audio/vo16.wav',dtype='float32')[0]; n=len(A)/16000
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
P="Brake dabaya, gaadi tez bhaagi, brake fail, pair galat pedal par tha, hadbadi, accelerator, dimaag, zor se dabaya, driver ko pata nahi chalta, pair uthao, brake dhoondo, poora dabao, YES ya NO, sach bolna"
t=0
while t<n:
    seg,_=m.transcribe(A[int(t*16000):int(min(n,t+6)*16000)],language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=P)
    print('%.1f'%t,' '.join('%s@%.2f'%(w.word.strip(),t+w.start) for s in seg for w in s.words),flush=True); t+=6
