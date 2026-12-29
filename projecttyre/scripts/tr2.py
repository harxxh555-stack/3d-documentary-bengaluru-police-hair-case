import soundfile as sf, sys
from faster_whisper import WhisperModel
A=sf.read('/home/user/projecttyre/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
for a,b,p in ((0,2.45,'सौ की स्पीड और टायर फट गया'),(2.45,5.0,'ज़ोर से ब्रेक मारा और गाड़ी घूम गई'),(5.1,9.05,'तीन करोड़ की मेबैक हो या नॉर्मल गाड़ी गलती सेम'),(24.9,28.8,'स्पीड कम हो जाए तब हल्का ब्रेक और साइड में रोको'),(28.8,33.45,'और टायर फटता क्यों है अक्सर ज़्यादा हवा से नहीं कम हवा से'),(33.45,37.05,'टायर अंदर से गर्म होता है और फिर बूम'),(37.05,43.46,'सच बताओ इस महीने हवा चेक की यस या नो सेव कर लो क्योंकि किसी दिन'),(19.9,24.9,'एक्सेलरेटर से पैर धीरे धीरे हटाओ गाड़ी खुद स्लो होगी')):
    seg,_=m.transcribe(A[int(a*16000):int(b*16000)],language='hi',word_timestamps=True,beam_size=1,condition_on_previous_text=False,initial_prompt=None if 'np' in sys.argv else p,temperature=0)
    print(a,' '.join('%s@%.2f'%(w.word.strip(),a+w.start) for s in seg for w in s.words),flush=True)
