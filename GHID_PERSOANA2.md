# 📋 Ghid pentru Persoana 2: Preprocesare + Data Card + Validare Dataset

## 🎯 Responsabilități

Ca Persoana 2, te ocupi de:
- ✅ Preprocesarea datelor audio (DEJA FINALIZAT)
- ✅ Crearea Data Card-urilor (DEJA FINALIZAT)
- 🔄 Validarea calității datelor
- 🔄 Curățarea și îmbunătățirea dataset-ului
- 📊 Documentarea finală a procesului

---

## ✅ Ce s-a făcut deja

### 1. Preprocesare Audio
Scriptul `src/scripts/segment.py` a procesat audio-ul astfel:
- Conversie la **16kHz, Mono, 16-bit WAV**
- Segmentare automată pe bază de pauze (min 700ms)
- Păstrare doar a segmentelor > 2 secunde
- Rezultat: **194 segmente audio** în `src/data/processed/`

### 2. Transcriere automată
Scriptul `src/scripts/gen_manifests.py` a folosit **Whisper large-v3** pentru:
- Transcriere automată text
- Calcularea duratei fiecărui segment
- Generare manifeste JSONL

### 3. Data Cards
Documentația completă pentru fiecare sursă:
- `src/data/docs/v1.md` - Ion Creangă (voce masculină, narativ)
- `src/data/docs/v2.md` - Matematică clasa IV (voce feminină, didactic)

### 4. Split Train/Val/Test
Datele au fost împărțite:
- **Train**: 155 segmente (80%)
- **Val**: 19 segmente (10%)
- **Test**: 20 segmente (10%)

---

## 🔍 Ce mai trebuie făcut

### Pas 1: Verificarea calității transcrierii

**Acțiune**: Verifică manual câteva transcrieri pentru a identifica erori.

```bash
# Rulează scriptul de verificare
python src/scripts/check_manifests.py
```

**Ce să verifici**:
1. Deschide aleatoriu 10-15 fișiere audio din `src/data/processed/`
2. Ascultă și compară cu textul din manifestele JSONL
3. Notează erorile comune:
   - Cuvinte greșit recunoscute
   - Semne de punctuație lipsă
   - Cifre greșit transcrise
   - Regionalisme netranscrise corect

**Exemplu de verificare manuală**:
```python
import json
import random

# Citește train manifest
with open('src/data/manifests/train_manifest.jsonl', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Alege 10 aleatorii
sample = random.sample(lines, 10)

for line in sample:
    data = json.loads(line)
    print(f"\n🔊 Audio: {data['audio_filepath']}")
    print(f"⏱️  Durată: {data['duration']}s")
    print(f"📝 Text: {data['text']}")
    print("-" * 60)
```

### Pas 2: Curățarea datelor problematice

**Identifică și elimină**:
- Segmente prea scurte (< 1 secundă) sau prea lungi (> 15 secunde)
- Segmente cu zgomot excesiv
- Transcrieri evidente greșite

**Script pentru verificare lungime**:
```python
import json

def check_duration_distribution(manifest_path):
    durations = []
    with open(manifest_path, 'r', encoding='utf-8') as f:
        for line in f:
            data = json.loads(line)
            durations.append(data['duration'])

    print(f"📊 Statistici durate:")
    print(f"   Min: {min(durations):.2f}s")
    print(f"   Max: {max(durations):.2f}s")
    print(f"   Medie: {sum(durations)/len(durations):.2f}s")
    print(f"   Total ore: {sum(durations)/3600:.2f}h")

    # Segmente prea lungi (> 15s)?
    long_segments = [d for d in durations if d > 15]
    if long_segments:
        print(f"   ⚠️  {len(long_segments)} segmente > 15s")

# Rulează pentru fiecare manifest
for manifest in ['train_manifest.jsonl', 'val_manifest.jsonl', 'test_manifest.jsonl']:
    print(f"\n🔍 {manifest}")
    check_duration_distribution(f'src/data/manifests/{manifest}')
```

### Pas 3: Normalizare text (opțional, dar recomandat)

**Standardizează**:
- Majuscule/minuscule consecvente
- Normalizare cifre (ex: "123" vs "o sută douăzeci și trei")
- Eliminare caractere speciale nedorite

**Exemplu script normalizare**:
```python
import json
import re

def normalize_text(text):
    # Elimină spații multiple
    text = re.sub(r'\s+', ' ', text)
    # Trim
    text = text.strip()
    # Normalizează ghilimele
    text = text.replace('"', '"').replace('"', '"')
    text = text.replace(''', "'").replace(''', "'")
    return text

def normalize_manifest(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f_in:
        with open(output_path, 'w', encoding='utf-8') as f_out:
            for line in f_in:
                data = json.loads(line)
                data['text'] = normalize_text(data['text'])
                f_out.write(json.dumps(data, ensure_ascii=False) + '\n')
    print(f"✅ Normalizat: {output_path}")

# Exemplu utilizare (doar după ce verifici manual!)
# normalize_manifest('src/data/manifests/train_manifest.jsonl',
#                    'src/data/manifests/train_manifest_normalized.jsonl')
```

### Pas 4: Completarea Data Card-ului final

Creează un Data Card unificat pentru întregul dataset:

**Fișier**: `src/data/docs/DATASET_FINAL.md`

**Template**:
```markdown
# 📊 Data Card: Dataset Final ASR Română

## 1. Sumar General
- **Nume dataset**: UTM-IA-Lab3-RO-ASR
- **Limba**: Română (Republica Moldova)
- **Total ore audio**: [calculează]
- **Total segmente**: 194
- **Surse**: 2 (Ion Creangă + Matematică clasa IV)
- **Diversitate voci**: 2 (1 masculină, 1 feminină)

## 2. Distribuție Date
| Split | Segmente | Procent | Ore aprox |
|-------|----------|---------|-----------|
| Train | 155      | 80%     | [calc]    |
| Val   | 19       | 10%     | [calc]    |
| Test  | 20       | 10%     | [calc]    |

## 3. Caracteristici Audio
- Format: WAV, 16kHz, Mono, 16-bit
- Durată medie segment: [calc] secunde
- Calitate: Înaltă (studio + semi-profesional)

## 4. Caracteristici Lingvistice
- Dialect: Moldovenesc standard + arhaisme (v1)
- Domenii: Literatură + Matematică
- Provocări: Regionalisme, terminologie tehnică

## 5. Limitări
- Dataset mic (< 1 oră total)
- Doar 2 vorbitori
- Lipsă diversitate contexte (doar narativ + didactic)
- Posibile erori în transcrierile Whisper

## 6. Utilizare Recomandată
- Fine-tuning pe RobinASR pre-antrenat
- Testare capacitate generalizare pe accent moldovenesc
- Benchmark pentru ASR educațional românesc
```

### Pas 5: Raport de preprocesare

Creează `src/data/docs/RAPORT_PREPROCESARE.md` cu:

```markdown
# 📝 Raport Preprocesare - Persoana 2

## Proces Desfășurat

### 1. Standardizare Audio
- **Tool utilizat**: pydub
- **Parametri**: 16kHz, Mono, 16-bit WAV
- **Input**: 2 fișiere brute (v1.mp3, v2.mp4)
- **Output**: 194 segmente WAV

### 2. Segmentare
- **Metodă**: split_on_silence
- **Praguri**:
  - min_silence_len=700ms
  - silence_thresh=dBFS-14
  - keep_silence=400ms
- **Filtru**: Doar segmente > 2s

### 3. Transcriere
- **Model**: Whisper large-v3
- **Configurare**:
  - beam_size=5
  - language=ro
  - device=cuda (GPU)
- **Timp procesare**: [înregistrează]

### 4. Verificare Calitate

#### Eșantion verificat manual: [X] segmente
- **Acuratețe estimată**: [%]
- **Erori comune identificate**:
  1. [exemplu eroare 1]
  2. [exemplu eroare 2]

#### Probleme găsite:
- [ ] Segmente prea lungi (> 15s): [număr]
- [ ] Segmente cu zgomot: [număr]
- [ ] Transcrieri evidente greșite: [număr]

### 5. Acțiuni Corective
- [x] Eliminat segment X (motiv: zgomot)
- [x] Corectat manual transcrierea pentru Y
- etc.

## Statistici Finale

| Metrică | Valoare |
|---------|---------|
| Total ore audio | [X.XX]h |
| Segmente finale | [XXX] |
| Acuratețe transcribere (estimat) | [XX]% |
| Rate duplicare | 0% |

## Concluzii
[Scrie aici observațiile tale despre calitatea datelor]
```

---

## 🛠️ Tooluri și Comenzi Utile

### Ascultare segment rapid (Windows)
```bash
# Folosind VLC din CMD
"C:\Program Files\VideoLAN\VLC\vlc.exe" "src/data/processed/v1/v1_seg_001.wav"
```

### Inspectare manifest
```python
import json

# Citește primele 5 intrări
with open('src/data/manifests/train_manifest.jsonl', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if i >= 5: break
        data = json.loads(line)
        print(f"{data['audio_filepath']}: {data['text'][:50]}...")
```

### Statistici rapide
```bash
# Număr linii în fiecare manifest
wc -l src/data/manifests/*.jsonl

# Găsește cel mai lung text
python -c "import json; lines = open('src/data/manifests/train_manifest.jsonl').readlines(); print(max(lines, key=lambda x: len(json.loads(x)['text'])))"
```

---

## ✅ Checklist Final Persoana 2

- [ ] Am rulat `check_manifests.py` și toate fișierele există
- [ ] Am verificat manual 10-15 transcrieri aleatorii
- [ ] Am identificat și documentat erorile comune
- [ ] Am curățat date problematice (dacă exista)
- [ ] Am calculat statistici finale (total ore, acuratețe etc.)
- [ ] Am creat `DATASET_FINAL.md`
- [ ] Am creat `RAPORT_PREPROCESARE.md`
- [ ] Dataset-ul este gata pentru antrenare (Persoana 3)

---

## 📚 Resurse Utile

- [Whisper Documentation](https://github.com/openai/whisper)
- [pydub Documentation](https://github.com/jiaaro/pydub)
- [JSONL Format](https://jsonlines.org/)
- [Data Card Template](https://huggingface.co/docs/hub/datasets-cards)

---

**Succes! Dacă ai întrebări, consultă colegii sau profesorul.**
