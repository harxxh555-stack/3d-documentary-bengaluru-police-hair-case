import soundfile as sf
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectchain/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
for a,b in [(16.0,18.95),(18.9,22.4),(22.6,26.2),(26.1,29.4),(29.4,32.2),(35.1,37.72)]:
    seg,_=m.transcribe(A[int(a*16000):int(b*16000)],language='hi',word_timestamps=True,beam_size=4,condition_on_previous_text=False,initial_prompt="Engine mein pressure girta hai, driver turant samajh jaata hai. Tum chup-chaap baith bhi jao")
    print(a,b,' '.join('%s@%.2f'%(w.word.strip(),a+w.start) for s in seg for w in s.words),flush=True)
