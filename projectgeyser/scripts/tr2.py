import soundfile as sf, sys
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectgeyser/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
import numpy as np
for a,b,p in ((0,2.9,'गीज़र ऑन छोड़ दिया और बाथरूम उड़ गया'),(3.2,7.8,'गीज़र पुराना था नहीं बस एक छोटा सा वाल्व जाम था'),(8.0,12.2,'थर्मोस्टेट खराब हुआ तो पानी गर्म होता गया होता गया'),(12.2,15.1,'सौ डिग्री से भी ऊपर फिर भी उबला नहीं'),(15.3,18.0,'क्योंकि बंद टैंक का प्रेशर उसे रोक रहा था'),(18.0,21.7,'ये प्रेशर सेफ्टी वाल्व निकालता है पर वो तो जाम था'),(21.7,24.7,'टैंक फटा और पानी एक पल में भाप'),(33.8,37.0,'तुम्हारा गीज़र अभी ऑन है यस या नो'),(36.9,39.4,'जाके देखो कहीं तुमने भी')):
    x=A[int(a*16000):int(b*16000)].copy(); x*=.5/max(.01,abs(x).max()); x=np.r_[np.zeros(4800,'f'),x,np.zeros(8000,'f')]
    seg,_=m.transcribe(x,language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=p,temperature=0)
    print(' '.join('%s@%.2f'%(w.word.strip(),a-.3+w.start) for s in seg for w in s.words),flush=True)
