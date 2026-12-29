import soundfile as sf, sys
from faster_whisper import WhisperModel
F_=sys.argv[1]; A=sf.read(F_,dtype='float32')[0]; n=len(A)/16000
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
P="Sau ki speed aur tyre phat gaya, zor se brake maara, gaadi ghoom gayi, teen crore ki Maybach ho ya normal gaadi, galti same, phate tyre ki taraf khinchti hai, control khatam, steering kaske pakdo, dono haathon se, seedhi rakho, accelerator se pair dheere dheere hatao, gaadi khud slow hogi, speed kam ho jaye tab halka brake, side mein roko, tyre phatta kyun hai, aksar zyada hawa se nahi, kam hawa se, andar se garam, boom, sach batao, is mahine hawa check ki, yes ya no, save kar lo, kisi din"
t=0
while t<n:
    seg,_=m.transcribe(A[int(t*16000):int(min(n,t+11)*16000)],language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=P)
    print('%.1f'%t,' '.join('%s@%.2f'%(w.word.strip(),t+w.start) for s in seg for w in s.words),flush=True); t+=11
