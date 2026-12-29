import soundfile as sf, sys
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectsim/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
P=((0,16,'एक जनवरी के बाद नया व्हाट्सऐप बनाया और अकाउंट बना ही नहीं क्योंकि अब नया अकाउंट आपके सिम से चिपक जाएगा जिस नंबर से अकाउंट बनाओगे वही सिम उसी फोन में होना ज़रूरी होगा'),(12,29.8,'वही सिम उसी फोन में होना ज़रूरी होगा ऐप खुद चेक करेगा कि सिम सच में इस फोन में है या नहीं इसका असली टारगेट फेक नंबर्स और स्कैम वाले अकाउंट्स पुराना अकाउंट है घबराओ मत फिलहाल चलता रहेगा पर नया अकाउंट बनाना हो तो सिम साथ में डालना वरना'))
a,b,p=P[int(sys.argv[1])]
seg,_=m.transcribe(A[int(a*16000):int(b*16000)],language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=p,temperature=0)
print(a,' '.join('%s@%.2f-%.2f'%(w.word.strip(),a+w.start,a+w.end) for s in seg for w in s.words),flush=True)
