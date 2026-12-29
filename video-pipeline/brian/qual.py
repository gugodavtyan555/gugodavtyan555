import sys,librosa,numpy as np
for f in sys.argv[1:]:
    y,sr=librosa.load(f,sr=None); S=np.abs(librosa.stft(y,n_fft=2048))**2; fr=librosa.fft_frequencies(sr=sr,n_fft=2048)
    e=S.sum(0); act=e>np.percentile(e,40); sil=e<np.percentile(e,8)
    hi=S[(fr>4000)&(fr<9000)][:,act].sum()/S[:,act].sum(); roll=np.median(librosa.feature.spectral_rolloff(S=S,sr=sr,roll_percent=0.95)[0][act])
    nf=10*np.log10(S[:,sil].mean()+1e-12)-10*np.log10(S[:,act].mean()+1e-12)
    print(f,'sr',sr,'hi4-9k %.4f'%hi,'rolloff95 %.0f'%roll,'noise-floor %.1f dB'%nf)
