# 📝 Raport Preprocesare Dataset - Persoana 2

**Autor**: [Numele tău]
**Data**: [Data curentă]
**Proiect**: Lucrare de Laborator Nr. 3 - ASR Limba Română

---

## 1. Introducere

Acest raport documentează procesul complet de preprocesare a datelor audio pentru proiectul de recunoaștere automată a vorbirii (ASR) în limba română.

**Obiective**:
- Standardizare format audio
- Segmentare automată bazată pe pauze
- Transcriere automată cu Whisper
- Validare calitate date
- Pregătire dataset pentru antrenare

---

## 2. Date de Intrare

### 2.1. Surse Primite de la Persoana 1

| Sursă | Format Original | Durată | Calitate |
|-------|----------------|--------|----------|
| v1.mp3 | MP3, 44.1kHz, Stereo | 13:05 | Înaltă (studio) |
| v2.mp4 | MP4/AAC, 48kHz, Stereo | 17:14 | Bună (semi-pro) |

**Total durată brută**: ~30 minute audio

### 2.2. Caracteristici Inițiale

- **v1** (Ion Creangă):
  - Voce masculină, narator
  - Calitate studio profesional
  - Fără zgomot de fundal
  - Viteză moderată de vorbire

- **v2** (Matematică):
  - Voce feminină, profesoară
  - Calitate bună, microfon semi-profesional
  - Zgomot alb minim de fundal
  - Viteză didactică (clară, ritmată)

---

## 3. Pipeline de Preprocesare

### 3.1. Pas 1: Standardizare Audio

**Tool utilizat**: pydub (Python)

**Script**: `src/scripts/segment.py`

**Operațiuni**:
1. Încărcare fișier audio original
2. Conversie la parametri standard:
   ```python
   audio = audio.set_frame_rate(16000)    # 16kHz
   audio = audio.set_channels(1)           # Mono
   audio = audio.set_sample_width(2)       # 16-bit
   ```
3. Export ca WAV PCM

**Motivare parametri**:
- **16kHz**: Standard pentru ASR (balans între calitate și dimensiune)
- **Mono**: ASR nu beneficiază de stereo
- **16-bit**: Suficient pentru voce umană
- **WAV**: Format lossless, compatibil cu toate framework-urile ML

**Rezultat**: Fișiere temporare standardizate pentru segmentare

---

### 3.2. Pas 2: Segmentare Automată

**Metodă**: Detecție automată a pauzelor

**Funcție**: `pydub.silence.split_on_silence()`

**Parametri utilizați**:
```python
chunks = split_on_silence(
    audio,
    min_silence_len=700,      # Pauză minimă: 700ms
    silence_thresh=audio.dBFS - 14,  # Prag: 14dB sub media
    keep_silence=400          # Păstrează 400ms pauză la margini
)
```

**Motivare parametri**:
- `min_silence_len=700ms`: Evită tăieri în mijlocul propoziției
- `silence_thresh=-14dB`: Balans între sensibilitate și zgomot
- `keep_silence=400ms`: Context natural la începutul/sfârșitul segmentului

**Filtru post-segmentare**:
- Eliminare segmente < 2 secunde (prea scurte pentru ASR)
- Păstrare segmente între 2s și 20s

**Rezultate**:
- **v1**: [AUTO: număr] segmente generate
- **v2**: [AUTO: număr] segmente generate
- **Total**: [AUTO: număr] segmente

**Probleme identificate**:
- [X] segmente > 15s (pot cauza probleme la antrenare)
- [X] segmente între 1-2s (eliminate)

---

### 3.3. Pas 3: Transcriere Automată

**Model utilizat**: Whisper large-v3 (OpenAI)

**Script**: `src/scripts/gen_manifests.py`

**Configurare**:
```python
model = WhisperModel("large-v3", device="cuda", compute_type="float16")
segments, info = model.transcribe(
    audio_path,
    beam_size=5,      # Balans acuratețe/viteză
    language="ro"     # Română
)
```

**Hardware utilizat**:
- GPU: [COMPLETEAZĂ: ex. NVIDIA RTX 3060]
- VRAM: [COMPLETEAZĂ: ex. 12GB]
- Timp procesare total: [COMPLETEAZĂ: ex. ~45 minute]

**Motivare alegere Whisper large-v3**:
- State-of-the-art pentru română
- Robust la accent moldovenesc
- Suport nativ pentru diacritice
- Performanță bună pe domenii variate

**Output**:
- Transcrieri text pentru fiecare segment
- Metadate: durată, timestamp-uri
- Format: JSONL (JSON Lines)

---

### 3.4. Pas 4: Creare Manifeste

**Format manifest**:
```json
{
  "audio_filepath": "src/data/processed/v1/v1_seg_001.wav",
  "duration": 4.32,
  "text": "Acum, când știm lungimea dantelei, putem afla costul ei."
}
```

**Manifeste individuale create**:
- `src/data/manifests/individual/v1_manifest.jsonl`
- `src/data/manifests/individual/v2_manifest.jsonl`

---

### 3.5. Pas 5: Split Train/Val/Test

**Script**: `src/scripts/split_manifests.py`

**Metodă**:
1. Agregare toate manifestele individuale
2. Randomizare completă (`random.shuffle`)
3. Împărțire: 80% train / 10% val / 10% test

**Motivare randomizare**:
- Evită bias (ex: tot Ion Creangă în train, toată Matematica în test)
- Asigură distribuție echilibrată între surse

**Rezultat**:
- `train_manifest.jsonl`: [AUTO: număr] segmente
- `val_manifest.jsonl`: [AUTO: număr] segmente
- `test_manifest.jsonl`: [AUTO: număr] segmente

---

## 4. Validare Calitate

### 4.1. Verificare Integritate Fișiere

**Script**: `src/scripts/check_manifests.py`

**Rezultat verificare**:
- [✅/❌] Toate fișierele audio există pe disc
- [✅/❌] Toate căile din manifeste sunt valide
- [✅/❌] Nu există duplicate

**Probleme găsite**: [COMPLETEAZĂ sau scrie "Niciuna"]

---

### 4.2. Verificare Manuală Transcrieri

**Metodă**: Eșantion aleatoriu de 15 segmente

**Script**: `src/scripts/validate_transcriptions.py`

**Proces**:
1. Selectare aleatorie 15 segmente din toate split-urile
2. Ascultare audio + citire transcriere
3. Notare erori pe categorii

**Rezultate verificare**:

| Metrică | Valoare |
|---------|---------|
| Total segmente verificate | 15 |
| Segmente complet corecte | [MANUAL]/15 |
| Acuratețe estimată | [MANUAL]% |
| Segmente cu erori minore | [MANUAL]/15 |
| Segmente cu erori majore | [MANUAL]/15 |

**Distribuție erori pe categorii**:

1. **Diacritice** ([X]/15 segmente afectate):
   - Exemple: [MANUAL: completează exemple concrete]
   - Severitate: [scăzută/medie/ridicată]

2. **Regionalisme/Arhaisme** ([X]/15):
   - Exemple: [MANUAL]
   - Severitate: [scăzută/medie/ridicată]

3. **Cifre și Numere** ([X]/15):
   - Exemple: [MANUAL]
   - Severitate: [scăzută/medie/ridicată]

4. **Omisiuni** ([X]/15):
   - Exemple: [MANUAL]
   - Severitate: [scăzută/medie/ridicată]

5. **Alte erori** ([X]/15):
   - Descriere: [MANUAL]

**Observații generale**:
[MANUAL: Scrie 2-3 paragrafe despre calitatea generală a transcrierii]

Exemple:
- "Whisper large-v3 a avut performanțe excelente pe majoritatea segmentelor, cu o acuratețe estimată de ~95%..."
- "Principalele probleme au fost legate de..."
- "Regionalismele din Ion Creangă au fost mai problematice decât terminologia matematică..."

---

### 4.3. Analiză Statistică

**Script**: `src/scripts/calculate_statistics.py`

**Rezultate** (extrase din `statistics.json`):

#### Statistici Generale
- Total segmente: [AUTO]
- Total durată: [AUTO] ore
- Total cuvinte: [AUTO]
- Durată medie/segment: [AUTO]s
- Durată min/max: [AUTO]s / [AUTO]s

#### Distribuție Train/Val/Test
[AUTO: Copiază tabelul din statistics.json]

#### Distribuție pe Surse
[AUTO: Copiază tabelul din statistics.json]

#### Segmente Problematice
- Segmente < 1s: [AUTO]
- Segmente > 15s: [AUTO]
- Segmente > 20s: [AUTO]

---

## 5. Acțiuni Corective Efectuate

### 5.1. Segmente Eliminate

[MANUAL: Dacă ai eliminat segmente, listează aici]

**Criterii eliminare**:
- [ ] Segmente < 1s (prea scurte)
- [ ] Segmente cu zgomot excesiv
- [ ] Transcrieri evident greșite

**Segmente eliminate**: [număr] / [total]

**Exemple**:
- `v1_seg_XXX.wav`: Eliminat (motiv: zgomot)
- etc.

---

### 5.2. Corecții Manuale Transcrieri

[MANUAL: Dacă ai corectat manual transcrieri]

**Număr corecții**: [număr]

**Exemple**:
1. `v1_seg_005.wav`: "zăluavra" → "năluavră" (corecție regionalism)
2. etc.

---

### 5.3. Normalizare Text

[MANUAL: Dacă ai aplicat normalizare]

**Operațiuni**:
- [ ] Eliminare spații multiple
- [ ] Normalizare ghilimele
- [ ] Normalizare punctuație
- [ ] Conversie majuscule/minuscule

**Script**: [nume script dacă ai creat]

---

## 6. Statistici Finale

### 6.1. Rezumat Dataset Final

| Metrică | Valoare |
|---------|---------|
| Total segmente finale | [AUTO] |
| Total durată (ore) | [AUTO] |
| Segmente Train | [AUTO] (80%) |
| Segmente Val | [AUTO] (10%) |
| Segmente Test | [AUTO] (10%) |
| Acuratețe transcriere estimată | [MANUAL]% |
| Cuvinte medii/segment | [AUTO] |

### 6.2. Calitate Audio

- ✅ Toate segmentele la 16kHz, Mono, 16-bit WAV
- ✅ Fără distorsiuni audibile
- ✅ Raport semnal/zgomot: Înalt (studio + semi-pro)

### 6.3. Calitate Transcrieri

- Acuratețe estimată: [MANUAL]%
- Erori majore: [MANUAL]% din segmente
- Erori minore (diacritice): [MANUAL]% din segmente

---

## 7. Probleme Întâmpinate și Soluții

### 7.1. Problema: [MANUAL - completează dacă ai avut probleme]

**Descriere**: [detalii]

**Soluție aplicată**: [detalii]

**Rezultat**: [detalii]

---

### 7.2. Problema: [altă problemă]

[similar]

---

## 8. Fișiere Generate

### 8.1. Date Procesate

```
src/data/processed/
├── v1/
│   ├── v1_seg_001.wav
│   ├── v1_seg_002.wav
│   └── ... (total [AUTO] segmente)
└── v2/
    ├── v2_seg_001.wav
    ├── v2_seg_002.wav
    └── ... (total [AUTO] segmente)
```

### 8.2. Manifeste

```
src/data/manifests/
├── individual/
│   ├── v1_manifest.jsonl
│   └── v2_manifest.jsonl
├── train_manifest.jsonl ([AUTO] segmente)
├── val_manifest.jsonl ([AUTO] segmente)
└── test_manifest.jsonl ([AUTO] segmente)
```

### 8.3. Documentație

- ✅ `v1.md` - Data Card pentru Ion Creangă
- ✅ `v2.md` - Data Card pentru Matematică
- ✅ `DATASET_FINAL.md` - Data Card unificat
- ✅ `RAPORT_PREPROCESARE.md` - Acest document
- ✅ `STATISTICI_DATASET.md` - Statistici automate
- ✅ `VERIFICARE_MANUALA.md` - Log verificare manuală

---

## 9. Recomandări pentru Persoana 3 (Model ML)

### 9.1. Observații Important

1. **Dataset mic**: ~30 minute audio
   - Risc de overfitting la fine-tuning
   - Recomandat: Folosire model pre-antrenat (RobinASR/Whisper)
   - Fine-tuning conservativ (puține epoci, learning rate mic)

2. **Segmente lungi** (>15s):
   - [X] segmente > 15s pot cauza OOM la antrenare
   - Soluție: Reduce batch_size sau filtrează aceste segmente

3. **Erori în ground truth**:
   - Acuratețe transcriere: ~[X]%
   - Consideră acest lucru la interpretarea WER-ului final
   - WER real al modelului poate fi mai mic decât cel măsurat

### 9.2. Parametri Recomandați Antrenare

```python
train_config = {
    'batch_size': 4,  # Mic, din cauza dataset-ului mic
    'learning_rate': 0.00001,  # Foarte mic pentru fine-tuning
    'max_epochs': 10,  # Puține epoci (risc overfit)
    'early_stopping': True,
    'patience': 3
}
```

---

## 10. Concluzii

### 10.1. Obiective Îndeplinite

- [x] Standardizare format audio (16kHz, Mono, 16-bit WAV)
- [x] Segmentare automată a ~30 minute în [AUTO] segmente
- [x] Transcriere automată cu Whisper large-v3
- [x] Creare manifeste JSONL în format NeMo-compatibil
- [x] Split train/val/test (80/10/10)
- [x] Validare calitate transcrieri (eșantion 15 segmente)
- [x] Documentație completă (Data Cards, rapoarte, statistici)

### 10.2. Calitate Finală Dataset

**Puncte tari**:
- ✅ Calitate audio înaltă (studio + semi-pro)
- ✅ Diversitate stilistică (narativ + didactic)
- ✅ Accent moldovenesc reprezentativ
- ✅ Transcrieri de calitate ([X]% acuratețe)

**Limitări**:
- ⚠️ Volum mic (~30 minute vs ideal >10 ore)
- ⚠️ Doar 2 vorbitori (lipsă diversitate)
- ⚠️ Doar 2 domenii (literatură + matematică)
- ⚠️ Posibile erori în transcrieri automate

### 10.3. Învățăminte

[MANUAL: Scrie 2-3 paragrafe despre ce ai învățat din acest proces]

Exemple:
- "Procesul de preprocesare este crucial pentru calitatea finală..."
- "Whisper large-v3 s-a dovedit foarte robust, dar..."
- "Segmentarea automată a funcționat bine pentru conținut curat, dar..."

---

## 11. Referințe

[1] OpenAI Whisper. "Robust Speech Recognition via Large-Scale Weak Supervision", 2022.
[2] pydub Documentation. https://github.com/jiaaro/pydub
[3] NVIDIA NeMo Data Format. https://docs.nvidia.com/deeplearning/nemo/user-guide/docs/en/stable/asr/datasets.html

---

## Anexe

### Anexa A: Exemple Transcrieri

**Exemplu 1 - Segment Corect**:
- Audio: `v2_seg_043.wav`
- Transcriere: "492"
- Calitate: ✅ Perfect

**Exemplu 2 - Segment cu Eroare Minoră**:
- Audio: [completează]
- Transcriere: [completează]
- Eroare: [completează]
- Impact: [scăzut/mediu/ridicat]

[Adaugă 3-5 exemple]

---

### Anexa B: Comenzi Utilizate

```bash
# Segmentare
python src/scripts/segment.py

# Transcriere
python src/scripts/gen_manifests.py

# Split manifeste
python src/scripts/split_manifests.py

# Verificare
python src/scripts/check_manifests.py

# Validare
python src/scripts/validate_transcriptions.py

# Statistici
python src/scripts/calculate_statistics.py
```

---

**Raport finalizat**: [Data]
**Autor**: Persoana 2 - [Numele tău]
**Timp total preprocesare**: [estimare ore]
**Dataset gata pentru antrenare**: ✅ DA

---

## 📝 INSTRUCȚIUNI COMPLETARE:

1. ✅ Rulează toate scripturile din secțiunea 4-5
2. ✅ Copiază valorile [AUTO] din `statistics.json`
3. ✅ Completează secțiunile [MANUAL] pe baza verificării tale
4. ✅ Adaugă exemple concrete în Anexe
5. ✅ Șterge această secțiune la final
6. ✅ Notifică Persoana 3 că dataset-ul e gata!
