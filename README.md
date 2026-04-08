# Model ASR

Am facut un model propriu care transforma vocea in text, in romana.

Nu am folosit Whisper sau alt model gata antrenat. Am facut singur:

- prelucrarea audio
- prelucrarea textului
- modelul
- antrenarea
- evaluarea

Modelul foloseste:

- `log-Mel spectrogram`
- `2 straturi CNN`
- `3 straturi BiGRU`
- `CTC Loss`

L-am antrenat pe datele din proiect, in mai multe etape:

1. prima antrenare
2. continuare din checkpoint
3. inca o continuare cu learning rate mai mic

Rezultate:

- la inceput: `WER 99.36%`, `CER 61.18%`
- la final: `WER 85.99%`, `CER 40.59%`

Modelul nu e bun inca, dar:

- este al meu
- e antrenat de la zero
- merge cap-coada
- produce text din audio

Ce spun la profesoara:

Am facut un model propriu de speech-to-text pentru limba romana. Nu am folosit un model pre-antrenat. Am implementat pipeline-ul complet: prelucrare audio, normalizare text, model, antrenare cu CTC si evaluare. Rezultatul final a fost `WER 85.99%` si `CER 40.59%`. Scorul nu este foarte bun, dar modelul este facut de mine si functioneaza complet.

Fisiere importante:

- `src/models/custom_asr/`
- `src/models/train_ctc.py`
- `src/models/evaluate_ctc.py`
- `src/models/infer_ctc.py`
- `models/custom_ctc_asr/`
- `results/predictions_custom_ctc.json`
