# 🤖 Raport Model ML - Persoana 3

**Autor**: [Numele tău]
**Data**: [Data curentă]
**Proiect**: Lucrare de Laborator Nr. 3 - ASR Limba Română

---

## 1. Introducere

Acest raport documentează procesul de evaluare și (opțional) fine-tuning al modelului de recunoaștere automată a vorbirii (ASR) pentru limba română.

**Obiective**:
- Evaluare baseline (model pre-antrenat fără fine-tuning)
- (Opțional) Fine-tuning pe dataset-ul local
- Calculare metrici WER și CER
- Identificare tipuri de erori comune
- Comparație performanță

---

## 2. Model(e) Utilizat(e)

### 2.1. Model Baseline: Whisper large-v3

**Descriere**:
- **Dezvoltator**: OpenAI
- **Versiune**: large-v3 (Februarie 2023)
- **Arhitectură**: Transformer encoder-decoder
- **Parametri**: ~1550 milioane
- **Antrenare**: 680.000 ore audio multilingv
- **Suport limba română**: DA (nativ)

**Motivare alegere**:
- State-of-the-art pentru ASR multilingv
- Performanță excelentă pe română
- Robust la accente și zgomot
- Ușor de folosit (faster-whisper)
- Nu necesită fine-tuning pentru rezultate bune

**Configurare utilizată**:
```python
model = WhisperModel("large-v3", device="cuda", compute_type="float16")
segments, info = model.transcribe(
    audio_path,
    beam_size=5,
    language="ro"
)
```

---

### 2.2. Model Fine-tuned (Opțional)

[COMPLETEAZĂ DOAR DACĂ AI FĂCUT FINE-TUNING]

**Model pre-antrenat**:
- Nume: [ex: stt_multilingual_fastconformer_hybrid_large_pc]
- Framework: NVIDIA NeMo
- Arhitectură: [ex: FastConformer]

**Parametri fine-tuning**:
- Batch size: [ex: 4]
- Learning rate: [ex: 0.00001]
- Optimizer: [ex: AdamW]
- Epoci: [ex: 10]
- Gradient clipping: [ex: 1.0]
- Timp antrenare: [ex: 45 minute]

**Hardware utilizat**:
- GPU: [ex: NVIDIA RTX 3060]
- VRAM: [ex: 12GB]
- CUDA version: [ex: 12.1]

---

## 3. Environment și Setup

### 3.1. Specificații Hardware

- **CPU**: [COMPLETEAZĂ: ex. Intel i7-12700]
- **RAM**: [COMPLETEAZĂ: ex. 32GB]
- **GPU**: [COMPLETEAZĂ: ex. NVIDIA RTX 3060 12GB sau "Fără GPU - CPU only"]
- **Stocare**: [COMPLETEAZĂ: ex. SSD NVMe 500GB]

### 3.2. Software și Dependințe

- **OS**: [COMPLETEAZĂ: ex. Windows 11 / Ubuntu 22.04]
- **Python**: [COMPLETEAZĂ: ex. 3.10.12]
- **PyTorch**: [COMPLETEAZĂ: ex. 2.1.0+cu121]
- **faster-whisper**: [COMPLETEAZĂ: ex. 0.9.0]
- **NeMo** (dacă ai folosit): [COMPLETEAZĂ: ex. 1.20.0]
- **CUDA** (dacă ai GPU): [COMPLETEAZĂ: ex. 12.1]

**Instalare dependințe**:
```bash
pip install faster-whisper==0.9.0
pip install jiwer pandas matplotlib
# Opțional pentru fine-tuning:
# pip install torch nemo_toolkit[asr]
```

---

## 4. Dataset de Evaluare

**Test set utilizat**: `src/data/manifests/test_manifest.jsonl`

**Caracteristici**:
- Total segmente: [AUTO: din predictions JSON]
- Durată totală: [AUTO: sumă durate] secunde
- Surse:
  - v1 (Ion Creangă): [AUTO: număr] segmente
  - v2 (Matematică): [AUTO: număr] segmente

**Reprezentativitate**:
- 10% din dataset total
- Distribuție randomizată între surse
- Acoperire: narativ + didactic

---

## 5. Rezultate

### 5.1. Metrici Principale

#### Baseline: Whisper large-v3

[AUTO: Copiază din results/predictions_baseline_whisper.json]

| Metrică | Valoare |
|---------|---------|
| **WER** (Word Error Rate) | [AUTO]% |
| **CER** (Character Error Rate) | [AUTO]% |
| Total segmente evaluate | [AUTO] |
| Timp mediu inferență/segment | [AUTO]s |

#### Fine-tuned Model (dacă există)

[COMPLETEAZĂ DOAR DACĂ AI FĂCUT FINE-TUNING]

| Metrică | Valoare |
|---------|---------|
| **WER** | [MANUAL]% |
| **CER** | [MANUAL]% |
| Total segmente evaluate | [MANUAL] |
| Timp mediu inferență/segment | [MANUAL]s |

---

### 5.2. Comparație Modele

[COMPLETEAZĂ DOAR DACĂ AI AMBELE MODELE]

| Metrică | Baseline (Whisper) | Fine-tuned | Diferență | Îmbunătățire |
|---------|-------------------|------------|-----------|--------------|
| WER (%) | [AUTO] | [MANUAL] | [±X.X] | [✅/❌] [X]% |
| CER (%) | [AUTO] | [MANUAL] | [±X.X] | [✅/❌] [X]% |

**Interpretare**:
- [MANUAL: Scrie dacă fine-tuning-ul a îmbunătățit sau nu rezultatele]
- [MANUAL: Posibile explicații pentru rezultate]

---

### 5.3. Interpretare WER

**WER: [X.X]%** (baseline)

Clasificare performanță:
- ✅ **Excelent**: WER < 10%
- ✅ **Bun**: WER 10-20%
- ⚠️  **Acceptabil**: WER 20-30%
- ❌ **Slab**: WER > 30%

**Rezultatul nostru**: [✅/⚠️/❌] [Clasificare]

**Context**:
- Whisper large-v3 pe română standard (literatură): WER ~5-10%
- Rezultatul nostru: WER ~[X]%
- **Explicație diferenței**: [MANUAL: ex. "Dataset mic, accent moldovenesc, domeniu specific"]

---

### 5.4. Distribuție Erori pe Severitate

[AUTO: Din error_analysis.csv]

| Severitate | Segmente | Procent | WER Range |
|-----------|----------|---------|-----------|
| Perfect (0%) | [AUTO] | [AUTO]% | 0% |
| Minore | [AUTO] | [AUTO]% | < 10% |
| Moderate | [AUTO] | [AUTO]% | 10-30% |
| Severe | [AUTO] | [AUTO]% | > 30% |

**Observații**:
- [MANUAL: Comentarii despre distribuție]

---

### 5.5. Performanță pe Surse

[AUTO: Din error_analysis.csv]

| Sursă | WER Mediu | Segmente | Observații |
|-------|-----------|----------|------------|
| v1 (Ion Creangă) | [AUTO]% | [AUTO] | [MANUAL: ex. "Mai multe erori pe regionalisme"] |
| v2 (Matematică) | [AUTO]% | [AUTO] | [MANUAL: ex. "Bună acuratețe pe terminologie"] |

**Analiză**:
- [MANUAL: Sursă cu performanță mai bună și de ce]
- [MANUAL: Diferențe între surse]

---

## 6. Analiză Erori

### 6.1. Tipuri de Erori Identificate

[AUTO: Din analyze_errors.py + MANUAL: analiză calitativă]

#### 1. Diacritice

**Frecvență**: [AUTO: număr segmente afectate] / [total]

**Exemple**:
- "împărțire" → "impartire"
- "număr" → "numar"
- "înmulțirea" → "inmultirea"

**Impact**: [MANUAL: scăzut/mediu/ridicat]

**Explicație**: [MANUAL: ex. "Whisper are tendinţa să omită diacritice în contexte ambigue"]

---

#### 2. Regionalisme și Arhaisme

**Frecvență**: [AUTO/MANUAL: număr]

**Exemple**:
- [MANUAL: Pune exemple concrete din verificarea ta]
- [ex: "năluavră" → transcris greșit]

**Impact**: [MANUAL: scăzut/mediu/ridicat]

**Explicație**: [MANUAL]

---

#### 3. Cifre și Numere

**Frecvență**: [AUTO: număr segmente cu cifre]

**Exemple**:
- "492" → [verifică cum a fost transcris]
- "123" vs "o sută douăzeci și trei"

**Impact**: [MANUAL]

**Explicație**: [MANUAL]

---

#### 4. Omisiuni și Adăugări

**Frecvență**: [AUTO: segmente cu diferențe mari de lungime]

**Exemple**:
- [MANUAL: Segmente unde lipsesc cuvinte]
- [MANUAL: Segmente cu cuvinte în plus]

**Impact**: [MANUAL]

---

#### 5. Alte Erori

[MANUAL: Descrie alte pattern-uri observate]

---

### 6.2. Top 5 Cele Mai Problematice Segmente

[AUTO: Din error_analysis.csv top 5]

#### 1. [Nume segment] - WER: [X]%

- **Audio**: `[cale]`
- **Ground Truth**: "[text]"
- **Predicție**: "[text]"
- **Eroare principală**: [MANUAL: diacritice/regionalisme/etc.]
- **Explicație**: [MANUAL]

[Repetă pentru top 5]

---

### 6.3. Vizualizări

**Grafice generate**:
1. `results/plots/wer_distribution.png` - Distribuția WER
2. `results/plots/length_vs_wer.png` - Corelație lungime vs WER
3. `results/plots/performance_by_source.png` - Comparație v1 vs v2

**Observații din grafice**:
- [MANUAL: Ce pattern-uri vezi în distribuția WER?]
- [MANUAL: Există corelație între lungime și WER?]
- [MANUAL: Care sursă performează mai bine?]

---

## 7. Experimente și Observații

### 7.1. Configurații Testate

[MANUAL: Dacă ai testat parametri diferiți]

| Configurație | WER | Observații |
|--------------|-----|------------|
| Whisper large-v3, beam=5 | [X]% | [Default] |
| [Alt config dacă ai testat] | [X]% | [Observații] |

---

### 7.2. Provocări Întâmpinate

#### Provocare 1: [MANUAL: Descrie]

**Problemă**: [detalii]

**Soluție**: [detalii]

**Rezultat**: [detalii]

---

### 7.3. Observații despre Dataset

**Impact calitate transcrieri ground truth**:
- Persoana 2 a estimat acuratețe transcriere: ~[X]%
- Acest lucru înseamnă că WER-ul real al modelului poate fi mai mic
- Erori în ground truth pot infla artificial WER-ul măsurat

**Exemplu**:
- Dacă ground truth are erori de 5% și modelul are WER 15%
- WER real al modelului ar putea fi ~10-12%

---

## 8. Concluzii

### 8.1. Performanță Generală

[MANUAL: Scrie 2-3 paragrafe]

Modelul Whisper large-v3 a obținut un WER de [X]% pe dataset-ul nostru, ceea ce reprezintă o performanță [excelentă/bună/acceptabilă]. Comparativ cu rezultatele raportate în literatură (WER ~5-10% pe română standard), rezultatul nostru este [mai bun/similar/mai slab] din cauza...

[Continuă analiza]

---

### 8.2. Răspunsuri la Întrebări Cheie

**1. Whisper e suficient de bun pentru accentul moldovenesc?**
[MANUAL: Răspunde pe baza rezultatelor]

**2. Fine-tuning-ul îmbunătățește performanța?** (dacă ai făcut)
[MANUAL: Răspunde]

**3. Care sunt limitările principale?**
[MANUAL: Listă limitări]

---

### 8.3. Învățăminte

[MANUAL: Ce ai învățat din acest proces?]

1. [ex: "Dataset-ul mic limitează beneficiile fine-tuning-ului"]
2. [ex: "Whisper e foarte robust out-of-the-box"]
3. [ex: "Diacriticele rămân o provocare"]

---

## 9. Recomandări

### 9.1. Pentru Îmbunătățire Dataset (Feedback pentru Persoana 2)

- [ ] [MANUAL: ex. "Corecție manuală transcrieri pentru top 10 erori severe"]
- [ ] [MANUAL: ex. "Adăugare mai multe surse audio"]
- [ ] [MANUAL: etc.]

### 9.2. Pentru Îmbunătățire Model

**Pe termen scurt**:
- [MANUAL: ex. "Post-procesare diacritice cu reguli"]
- [MANUAL: ex. "Data augmentation (speed, noise)"]

**Pe termen lung**:
- [MANUAL: ex. "Colectare >10 ore audio"]
- [MANUAL: ex. "Fine-tuning conservativ cu early stopping"]

---

## 10. Fișiere Generate

### 10.1. Rezultate

```
results/
├── predictions_baseline_whisper.json  # Predicții baseline
├── error_analysis.csv                 # Analiză detaliată erori
├── plots/
│   ├── wer_distribution.png
│   ├── length_vs_wer.png
│   └── performance_by_source.png
└── RAPORT_MODEL.md                    # Acest document
```

### 10.2. Modele (dacă ai făcut fine-tuning)

```
models/
└── romanian_asr_finetuned.nemo       # Model fine-tuned

checkpoints/
└── [checkpoints antrenare]
```

---

## 11. Referințe

[1] OpenAI. "Whisper: Robust Speech Recognition via Large-Scale Weak Supervision", 2022.
    https://arxiv.org/abs/2212.04356

[2] NVIDIA NeMo. "Neural Modules for Conversational AI", 2024.
    https://github.com/NVIDIA/NeMo

[3] Radford, A. et al. "Robust Speech Recognition via Large-Scale Weak Supervision", 2023.

[4] [Alte surse relevante]

---

## Anexe

### Anexa A: Comenzi Utilizate

```bash
# Testare baseline
python src/models/test_baseline_whisper.py

# Analiză erori
python src/models/analyze_errors.py

# (Opțional) Fine-tuning
# python src/models/train_nemo.py

# (Opțional) Evaluare fine-tuned
# python src/models/evaluate_nemo.py
```

---

### Anexa B: Exemple Predicții

**Exemplu 1 - Predicție Perfectă**:
- Audio: [cale]
- GT: "[text]"
- PRED: "[text]"
- WER: 0%

**Exemplu 2 - Predicție cu Eroare Minoră**:
- Audio: [cale]
- GT: "[text]"
- PRED: "[text]"
- WER: [X]%
- Eroare: [tip eroare]

[Adaugă 3-5 exemple reprezentative]

---

### Anexa C: Configurație Completă

[MANUAL: Include configurații complete dacă ai făcut fine-tuning]

```yaml
# train_config.yaml
model:
  sample_rate: 16000
  # ... etc
```

---

**Raport finalizat**: [Data]
**Autor**: Persoana 3 - [Numele tău]
**Timp total implementare**: [estimare ore]
**Dataset evaluat**: ✅ DA
**Rezultate documentate**: ✅ DA

---

## 📝 INSTRUCȚIUNI COMPLETARE:

1. ✅ Rulează `python src/models/test_baseline_whisper.py`
2. ✅ Rulează `python src/models/analyze_errors.py`
3. ✅ Copiază valorile [AUTO] din JSON-urile generate
4. ✅ Completează secțiunile [MANUAL] cu analizele tale
5. ✅ Adaugă graficele în document (referințe)
6. ✅ (Opțional) Dacă ai făcut fine-tuning, completează secțiunile respective
7. ✅ Șterge această secțiune la final
8. ✅ Notifică Persoana 4 că raportul e gata!
