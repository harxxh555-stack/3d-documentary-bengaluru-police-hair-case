import soundfile as sf
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectcrow/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3)
P="Ye kauwa roz ek sikka laata hai, moongfali, dabbe mein, dhakkan band, sadak se dhoondh ke laayega, gang, akhbaar nikla"
for a,b in ((0,4.6),(4.6,11.0),(11.0,15.2),(15.2,19.0),(19.0,22.5),(22.4,25.1),(25.1,29.65)):
    seg,_=m.transcribe(A[int(a*16000):int(b*16000)],language='hi',word_timestamps=True,beam_size=3,condition_on_previous_text=False,initial_prompt=P)
    print(a,b,' '.join('%s@%.2f'%(w.word.strip(),a+w.start) for s in seg for w in s.words),flush=True)
