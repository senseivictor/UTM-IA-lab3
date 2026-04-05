# 🎙️ Laborator 3: Recunoașterea Vorbirii - ASR pentru Limba Română

**Universitatea Tehnică a Moldovei - Inteligență Artificială**

Proiect de dezvoltare a unui model de recunoaștere automată a vorbirii (ASR) pentru limba română folosind materialele audio/video din tezaurul național.

---

## 📋 Cuprins

- [Despre Proiect](#despre-proiect)
- [Structura Echipei](#structura-echipei)
- [Arhitectura Proiectului](#arhitectura-proiectului)
- [Quick Start](#quick-start)
- [Workflow Complet](#workflow-complet)
- [Rezultate](#rezultate)
- [Resurse](#resurse)

---

## 🎯 Despre Proiect

### Scopul
Elaborarea unui model de Inteligență Artificială pentru recunoașterea vorbirii din materialele audio/video educaționale românești.

### Surse de Date
1. **Sursa RO**: [EducațieOnline.md - Clasa a IV-a](https://educatieonline.md/Video?class=4&discipline=6)
2. **Materiale adiționale**: Ion Creangă - Amintiri din copilărie (Audiobook)

### Tehnologii Utilizate
- **Preprocesare**: pydub, librosa
- **Transcriere**: Whisper large-v3 (OpenAI)
- **Model ASR**: RobinASR / NVIDIA NeMo Conformer
- **Evaluare**: jiwer (WER/CER)
- **Deep Learning**: PyTorch, PyTorch Lightning

---

## 👥 Structura Echipei

| Persoană | Responsabilități | Status | Ghid |
|----------|-----------------|--------|------|
| **Persoana 1** | Colectare date + organizare dataset | ✅ Complet | - |
| **Persoana 2** | Preprocesare + transcrieri + Data Card | 🔄 În progres | [GHID_PERSOANA2.md](GHID_PERSOANA2.md) |
| **Persoana 3** | Model ML + antrenare + testare | ⏳ În așteptare | [GHID_PERSOANA3.md](GHID_PERSOANA3.md) |
| **Persoana 4** | Evaluare + raport final + prezentare | ⏳ În așteptare | - |

---

## 📁 Arhitectura Proiectului

```
UTM-IA-lab3/
├── src/
│   ├── data/
│   │   ├── raw/                    # Audio brut (original)
│   │   ├── processed/              # Segmente WAV procesate
│   │   │   ├── v1/                 # Ion Creangă (120 segmente)
│   │   │   └── v2/                 # Matematică (74 segmente)
│   │   ├── manifests/              # Fișiere JSONL pentru antrenare
│   │   │   ├── individual/         # Manifeste per sursă
│   │   │   ├── train_manifest.jsonl   (155 segmente, 80%)
│   │   │   ├── val_manifest.jsonl     (19 segmente, 10%)
│   │   │   └── test_manifest.jsonl    (20 segmente, 10%)
│   │   └── docs/                   # Documentație dataset
│   │       ├── v1.md               # Data Card Ion Creangă
│   │       └── v2.md               # Data Card Matematică
│   │
│   ├── scripts/                    # Scripturi de procesare
│   │   ├── segment.py              # Segmentare audio
│   │   ├── gen_manifests.py        # Transcriere cu Whisper
│   │   ├── split_manifests.py      # Split train/val/test
│   │   └── check_manifests.py      # Validare integritate
│   │
│   └── models/                     # Scripturi antrenare/evaluare
│       ├── train.py                # Fine-tuning ASR
│       ├── evaluate.py             # Calcul WER/CER
│       └── train_config.yaml       # Configurare hyperparametri
│
├── results/                        # Rezultate experimentale
│   ├── predictions.json            # Predicții model
│   ├── error_analysis.csv          # Analiză erori
│   └── RAPORT_MODEL.md             # Raport final Persoana 3
│
├── models/                         # Modele salvate
│   └── romanian_asr_finetuned.nemo
│
├── checkpoints/                    # Checkpoint-uri antrenare
│
├── GHID_PERSOANA2.md              # Instrucțiuni Preprocesare
├── GHID_PERSOANA3.md              # Instrucțiuni Model ML
├── requirements.txt                # Dependințe Python
└── README.md                       # Acest fișier
```

---

## 🚀 Quick Start

### 1. Setup Inițial

```bash
# Clone repository (dacă e pe GitHub)
git clone <repository-url>
cd UTM-IA-lab3

# Creează environment virtual
python -m venv .venv

# Activează environment
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Instalează dependințe
pip install -r requirements.txt
```

### 2. Verificare Date

```bash
# Verifică că toate fișierele audio există
python src/scripts/check_manifests.py

# Output așteptat:
# ✅ Succes! Toate cele 155 fișiere audio sunt la locul lor.
```

### 3. Testare Rapidă (Inference)

```python
from faster_whisper import WhisperModel

# Încarcă Whisper
model = WhisperModel("large-v3", device="cuda", compute_type="float16")

# Testează pe un segment
segments, info = model.transcribe(
    "src/data/processed/v1/v1_seg_001.wav",
    beam_size=5,
    language="ro"
)

text = " ".join([s.text for s in segments])
print(f"Transcrierea: {text}")
```

---

## 🔄 Workflow Complet

### Faza 1: Colectare și Organizare (✅ COMPLET)
**Responsabil**: Persoana 1

- [x] Descărcare materiale video/audio
- [x] Organizare pe foldere
- [x] Extragere audio din video

**Output**: 2 fișiere audio brute (v1.mp3, v2.mp4)

---

### Faza 2: Preprocesare și Transcriere (✅ COMPLET)
**Responsabil**: Persoana 2

- [x] Conversie la 16kHz, Mono, 16-bit WAV
- [x] Segmentare automată pe pauze
- [x] Transcriere cu Whisper large-v3
- [x] Generare manifeste JSONL
- [x] Split train/val/test (80/10/10)
- [x] Data Cards pentru v1 și v2

**Output**:
- 194 segmente audio procesate
- Manifeste JSONL pentru antrenare
- Documentație completă

**Verificare Calitate** (în progres):
```bash
# Rulează verificări conform GHID_PERSOANA2.md
python src/scripts/check_manifests.py
```

---

### Faza 3: Antrenare și Testare Model (🔄 ÎN PROGRES)
**Responsabil**: Persoana 3

Opțiuni:
1. **Testare RobinASR via API** (fără GPU)
2. **Fine-tuning NeMo Conformer** (cu GPU)
3. **Baseline Whisper** (doar evaluare)

**Pași**:
```bash
# Instalare dependințe ML
pip install torch nemo_toolkit[asr] jiwer

# Testare baseline
python src/models/test_only.py

# SAU: Fine-tuning (cu GPU)
python src/models/train.py

# Evaluare
python src/models/evaluate.py
```

**Output așteptat**:
- WER (Word Error Rate): 15-30%
- CER (Character Error Rate): 5-15%
- Model salvat: `models/romanian_asr_finetuned.nemo`

**Ghid detaliat**: [GHID_PERSOANA3.md](GHID_PERSOANA3.md)

---

### Faza 4: Evaluare și Raport Final (⏳ ÎN AȘTEPTARE)
**Responsabil**: Persoana 4

- [ ] Compilare rezultate de la toți membrii echipei
- [ ] Calcul final WER/CER
- [ ] Analiză comparative (baseline vs fine-tuned)
- [ ] Identificare limitări și îmbunătățiri posibile
- [ ] Redactare raport final LaTeX/Markdown
- [ ] Pregătire prezentare

**Template raport**:
```markdown
1. Introducere și motivație
2. Dataset (Persoana 1 + 2)
   - Surse
   - Preprocesare
   - Statistici
3. Model și Metodologie (Persoana 3)
   - Arhitectură
   - Hyperparametri
   - Proces antrenare
4. Rezultate (Persoana 3 + 4)
   - Metrici (WER/CER)
   - Comparații
   - Analiză erori
5. Concluzii și Viitor
6. Bibliografie
```

---

## 📊 Rezultate Curente

### Dataset
- **Total audio**: ~30 minute
- **Segmente**: 194
- **Train/Val/Test**: 155 / 19 / 20
- **Vorbitori**: 2 (1M, 1F)
- **Dialecte**: Moldovenesc standard + arhaisme

### Model (în curs de evaluare)
| Metrică | Baseline (Whisper) | Fine-tuned (NeMo) |
|---------|-------------------|-------------------|
| WER     | TBD               | TBD               |
| CER     | TBD               | TBD               |

*Se va actualiza după completarea Fazei 3*

---

## 🛠️ Comenzi Utile

### Verificare Status
```bash
# Număr segmente per sursă
ls src/data/processed/v1/ | wc -l
ls src/data/processed/v2/ | wc -l

# Număr intrări în manifeste
wc -l src/data/manifests/*.jsonl
```

### Inspecție Date
```python
import json

# Citește primele 3 intrări din train
with open('src/data/manifests/train_manifest.jsonl', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if i >= 3: break
        data = json.loads(line)
        print(f"{data['audio_filepath']}: {data['text'][:60]}...")
```

### Reantrenare Completă (dacă e necesar)
```bash
# 1. Reprocesare audio
python src/scripts/segment.py

# 2. Retranscriere
python src/scripts/gen_manifests.py

# 3. Re-split
python src/scripts/split_manifests.py

# 4. Verificare
python src/scripts/check_manifests.py
```

---

## 📚 Resurse și Referințe

### Documentație Oficială
- [RobinASR](https://github.com/racai-ai/RobinASR) - Model ASR românesc
- [NVIDIA NeMo](https://docs.nvidia.com/deeplearning/nemo/user-guide/docs/en/stable/asr/intro.html)
- [Whisper](https://github.com/openai/whisper)
- [Papers with Code - ASR](https://paperswithcode.com/task/speech-recognition)

### API-uri Utile
- [RobinASR API](https://relate.racai.ro/index.php?path=robin/asr)
- [DeepSpeech (Rusă)](https://github.com/GeorgeFedoseev/DeepSpeech)

### Tutoriale
- [WER Calculation](https://github.com/jitsi/jiwer)
- [NeMo ASR Tutorial](https://colab.research.google.com/github/NVIDIA/NeMo/blob/stable/tutorials/asr/ASR_with_NeMo.ipynb)

---

## 🤝 Contribuții

### Persoana 1 - Pavalache Victor
- Colectare date (v1, v2)
- Segmentare inițială
- Data Card v1

### Persoana 2 - [Nume]
- Preprocesare completă
- Transcriere Whisper
- Data Card v2
- Validare calitate

### Persoana 3 - [Nume]
- Configurare environment ML
- Fine-tuning model
- Evaluare WER/CER

### Persoana 4 - [Nume]
- Raport final
- Prezentare
- Concluzii

---

## 📝 To-Do List

### Urgent (săptămâna curentă)
- [ ] Persoana 2: Verificare manuală transcrieri (sample 10-15 segmente)
- [ ] Persoana 2: Completare RAPORT_PREPROCESARE.md
- [ ] Persoana 3: Instalare dependințe ML (PyTorch + NeMo)
- [ ] Persoana 3: Rulare baseline Whisper pe test set

### Săptămâna viitoare
- [ ] Persoana 3: Fine-tuning NeMo (dacă are GPU)
- [ ] Persoana 3: Evaluare finală + RAPORT_MODEL.md
- [ ] Persoana 4: Compilare raport final
- [ ] Echipă: Review colectiv raport

### Înainte de prezentare
- [ ] Pregătire slide-uri
- [ ] Demo live (transcrierea unui segment)
- [ ] Q&A preparation

---

## ⚠️ Limitări Cunoscute

1. **Dataset mic**: ~30 minute audio (ideal: >10 ore pentru ASR)
2. **Diversitate limitată**: Doar 2 vorbitori
3. **Domenii restrânse**: Literatură + Matematică (lipsă: știri, conversații, etc.)
4. **Risc overfit**: Cu dataset mic, fine-tuning-ul poate overfita
5. **Calitate transcriere**: Whisper poate avea erori pe regionalisme

### Soluții Propuse
- Folosire model pre-antrenat (RobinASR) fără fine-tuning
- Data augmentation (speed perturbation, noise addition)
- Evaluare pe metrici calitative, nu doar WER
- Documentare detaliată a procesului (mai importantă decât rezultatul final)

---

## 📞 Contact

**Profesor**: [Nume Profesor]
**Asistent**: [Nume Asistent]
**Email**: [contact@utm.md]

**Echipă**:
- Persoana 1: [email]
- Persoana 2: [email]
- Persoana 3: [email]
- Persoana 4: [email]

---

## 📄 Licență

Proiect educațional - UTM 2026. Materiale audio din domeniul public și resurse educaționale deschise.

---

**Ultima actualizare**: 5 Aprilie 2026
**Versiune**: 1.0
**Status**: Faza 2 completă, Faza 3 în progres

---

**Succes echipei! 🚀**
