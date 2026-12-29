import soundfile as sf, sys
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectfog/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
P=((0,5.1,'कोहरे में हाई बीम जलाया और रास्ता गायब'),(5.1,9.9,'सामने सफेद दीवार और उसके पीछे ट्रक'),(9.9,15.4,'तीन करोड़ की मेबैक हो या नॉर्मल गाड़ी दोनों अंधी'),(15.4,25.1,'क्योंकि कोहरा मतलब हवा में पानी की छोटी छोटी बूंदें तेज़ लाइट उनसे टकराती है और सीधा तुम्हारी आँखों में वापस'),(25.1,32.8,'दूसरी गलती चलती गाड़ी में हज़ार्ड लाइट पीछे वाले को लगता है तुम रुके हो'),(32.8,41.1,'और तुम्हारा इंडिकेटर भी नहीं दिखता तो करना क्या है लो बीम और फॉग लाइट ऑन'))if sys.argv[1]=='a' else((35.4,42.4,'तो करना क्या है लो बीम और फॉग लाइट ऑन स्पीड कम'),(38.5,45.01,'और आगे वाली गाड़ी से लंबी दूरी सच बताओ यस या नो'),(0,45.01,None))
for a,b,p in P:
    seg,_=m.transcribe(A[int(a*16000):int(b*16000)],language='hi',word_timestamps=True,beam_size=1,condition_on_previous_text=False,initial_prompt=p,temperature=0,max_new_tokens=160)
    print(a,' '.join('%s@%.2f'%(w.word.strip(),a+w.start) for s in seg for w in s.words),flush=True)
