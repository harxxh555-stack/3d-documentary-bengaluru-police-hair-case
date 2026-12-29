"""Crowd walla + muffled raised voices, made from Kokoro TTS babble (original material, no samples).
Writes audio/sfx/walla_crowd.wav (40 s, 24 kHz mono) and audio/sfx/shout_f.wav, shout_m.wav."""
import random, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from kokoro_onnx import Kokoro
R = '/home/user/project'
import os
os.makedirs(R + '/audio/sfx', exist_ok=True)
k = Kokoro(R + '/assets/tts/kokoro-v1.0.onnx', R + '/assets/tts/voices-v1.0.bin')
rnd = random.Random(7)
SR = 24000
hi = ["अरे भाई क्या हो रहा है यहाँ", "देखो देखो, पुलिस आ गई", "क्या हुआ, कुछ झगड़ा है क्या", "वीडियो बना लो जल्दी",
      "मैडम से बात करो पहले", "अरे छोड़ो यार चलो", "यह तो बैंक का मामला है", "भीड़ मत लगाओ, साइड हो जाओ",
      "कौन है यह लड़की", "अरे रुको रुको", "सुबह से लाइन लगी है", "चलो चलो आगे बढ़ो"]
en = ["what is going on over there", "someone call the police", "hey, step back please", "no idea, something at the bank",
      "is she okay", "come on, let's go"]
voices_hi = ['hf_alpha', 'hf_beta', 'hm_omega', 'hm_psi']
voices_en = ['am_adam', 'af_bella', 'bm_george', 'af_sarah', 'am_michael', 'bf_emma']


def say(t, v, lang, speed):
    a, sr = k.create(t, voice=v, speed=speed, lang=lang)
    return np.asarray(a, np.float32)


L = 40 * SR
bed = np.zeros(L, np.float32)
for layer in range(26):
    pos = rnd.randint(0, int(1.5 * SR))
    while pos < L:
        if rnd.random() < 0.7:
            a = say(rnd.choice(hi), rnd.choice(voices_hi), 'hi', rnd.uniform(0.95, 1.25))
        else:
            a = say(rnd.choice(en), rnd.choice(voices_en), 'en-us', rnd.uniform(0.95, 1.2))
        a = a * rnd.uniform(0.25, 0.7)
        e = min(L, pos + len(a))
        bed[pos:e] += a[:e - pos]
        pos = e + rnd.randint(int(0.4 * SR), int(3.5 * SR))
# distance: band-limit + soft smear so individual words aren't intelligible
sos = butter(4, [180, 2200], 'bandpass', fs=SR, output='sos')
bed = sosfilt(sos, bed)
ir = np.exp(-np.linspace(0, 6, int(0.35 * SR))) * np.random.default_rng(1).standard_normal(int(0.35 * SR))
bed = np.convolve(bed, ir * 0.08, mode='full')[:L] + bed * 0.6
bed = bed / np.abs(bed).max() * 0.8
sf.write(R + '/audio/sfx/walla_crowd.wav', bed.astype(np.float32), SR)

# muffled raised voices (heard through distance / low-passed so no words are intelligible)
for name, v, lines in (('shout_f', 'hf_beta', ["मेरा पैसा क्यों नहीं निकल रहा! मुझे अभी चाहिए!", "दस मिनट? मैं कब से खड़ी हूँ!", "हाथ मत लगाओ!"]),
                       ('shout_m', 'hm_psi', ["मैडम, शांत हो जाइए!", "पीछे हटिए!", "लेडी पुलिस को बुलाओ!"])):
    parts = []
    for t in lines:
        a = say(t, v, 'hi', 1.25)
        parts += [a, np.zeros(int(0.35 * SR), np.float32)]
    a = np.concatenate(parts)
    a = np.tanh(a * 2.2)  # strained
    sos = butter(4, 900, 'lowpass', fs=SR, output='sos')
    a = sosfilt(sos, a)
    a = a / np.abs(a).max() * 0.8
    sf.write(R + f'/audio/sfx/{name}.wav', a.astype(np.float32), SR)
print('ok')
