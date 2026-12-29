import soundfile as sf, sys, numpy as np
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectsim/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
L=((0,2.8,'एक जनवरी के बाद नया व्हाट्सऐप बनाया'),(2.9,4.6,'और अकाउंट बना ही नहीं'),(4.4,8.0,'क्योंकि अब नया अकाउंट आपके सिम से चिपक जाएगा'),(8.0,10.0,'जिस नंबर से अकाउंट बनाओगे'),(9.9,13.1,'वही सिम उसी फोन में होना ज़रूरी होगा'),
(13.1,14.8,'ऐप खुद चेक करेगा'),(14.7,17.6,'कि सिम सच में इस फोन में है या नहीं'),(17.6,21.8,'इसका असली टारगेट फेक नंबर्स और स्कैम वाले अकाउंट्स'),(21.7,25.2,'पुराना अकाउंट है घबराओ मत फिलहाल चलता रहेगा'),(25.2,28.7,'पर नया अकाउंट बनाना हो तो सिम साथ में डालना'),(28.7,29.7,'वरना'))
for a,b,p in L[int(sys.argv[1])::2]:
    x=A[int(a*16000):int(b*16000)].copy(); x*=.5/max(.01,abs(x).max()); x=np.r_[np.zeros(4800,'f'),x,np.zeros(8000,'f')]
    seg,_=m.transcribe(x,language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=p,temperature=0)
    print('%05.1f '%a+' '.join('%s@%.2f'%(w.word.strip(),a-.3+w.start) for s in seg for w in s.words),flush=True)
