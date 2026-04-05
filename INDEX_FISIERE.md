# 📂 Index Complet Fișiere - Persoana 2 și 3

## 🎯 Fișiere Principale (CITEȘTE ACESTEA PRIMUL!)

| Fișier | Pentru | Scop | Prioritate |
|--------|--------|------|------------|
| **START_HERE.md** | P2 + P3 | Ghid rapid pas cu pas | ⭐⭐⭐ |
| **RAPORT_EXECUTIE_PERSOANA2.md** | P2 | CE SĂ POVESTEȘTI la prezentare | ⭐⭐⭐ |
| **RAPORT_EXECUTIE_PERSOANA3.md** | P3 | CE SĂ POVESTEȘTI la prezentare | ⭐⭐⭐ |

---

## 📜 Scripturi Executabile

### Pentru Persoana 2:

| Script | Ce face | Când să-l rulezi |
|--------|---------|------------------|
| `src/scripts/check_manifests.py` | Verifică că toate fișierele audio există | Pas 1 |
| `src/scripts/calculate_statistics.py` | Calculează statistici dataset | Pas 2 |
| `src/scripts/validate_transcriptions.py` | Selectează 15 segmente pentru validare manuală | Pas 3 |

### Pentru Persoana 3:

| Script | Ce face | Când să-l rulezi |
|--------|---------|------------------|
| `src/models/test_baseline_whisper.py` | Evaluează Whisper large-v3 pe test set | Pas 1 |
| `src/models/analyze_errors.py` | Analizează erori, generează grafice | Pas 2 |
| `src/models/train_nemo.py` | Fine-tuning cu NeMo (OPȚIONAL) | Pas 3 (opțional) |

---

## 📄 Template-uri pentru Rapoarte

### Pentru Persoana 2:

| Template | Destinație | Când să-l completezi |
|----------|------------|---------------------|
| `src/data/docs/DATASET_FINAL_TEMPLATE.md` | → `DATASET_FINAL.md` | După statistici + validare |
| `src/data/docs/RAPORT_PREPROCESARE_TEMPLATE.md` | → `RAPORT_PREPROCESARE.md` | După toate pașii |

**Cum să completezi**:
1. Copiază template-ul în fișier nou (fără `_TEMPLATE`)
2. Completează secțiunile `[AUTO]` cu date din `statistics.json`
3. Completează secțiunile `[MANUAL]` cu observațiile tale
4. Șterge secțiunea de instrucțiuni de la final

### Pentru Persoana 3:

| Template | Destinație | Când să-l completezi |
|----------|------------|---------------------|
| `results/RAPORT_MODEL_TEMPLATE.md` | → `RAPORT_MODEL.md` | După evaluare + analiză |

**Cum să completezi**:
1. Copiază template-ul în fișier nou (fără `_TEMPLATE`)
2. Completează secțiunile `[AUTO]` cu date din JSON-uri
3. Completează secțiunile `[MANUAL]` cu analizele tale
4. Șterge secțiunea de instrucțiuni de la final

---

## 📚 Ghiduri Detaliate

| Ghid | Pentru | Când să-l citești |
|------|--------|-------------------|
| `GHID_PERSOANA2.md` | P2 | Dacă ai întrebări detaliate |
| `GHID_PERSOANA3.md` | P3 | Dacă ai întrebări detaliate |
| `GHID_PERSOANA4.md` | P4 | Pentru raport final |
| `README.md` | Toți | Overview general proiect |
| `QUICK_REFERENCE.md` | Toți | Referință rapidă |

---

## 📊 Fișiere Generate (Output-uri)

### De către Persoana 2:

Acestea se generează automat când rulezi scripturile:

```
src/data/docs/
├── statistics.json          # Statistici în format JSON
├── STATISTICI_DATASET.md    # Statistici în format Markdown
├── VERIFICARE_MANUALA.md    # Template pentru verificare manuală
├── DATASET_FINAL.md         # Data Card (TU completezi)
└── RAPORT_PREPROCESARE.md   # Raport tehnic (TU completezi)
```

### De către Persoana 3:

Acestea se generează automat când rulezi scripturile:

```
results/
├── predictions_baseline_whisper.json  # Predicții + metrici
├── error_analysis.csv                 # Erori per segment
├── RAPORT_MODEL.md                    # Raport tehnic (TU completezi)
└── plots/                             # Grafice
    ├── wer_distribution.png           # Distribuție WER
    ├── length_vs_wer.png              # Lungime vs WER
    └── performance_by_source.png      # v1 vs v2
```

---

## 🗂️ Structura Completă Proiect

```
UTM-IA-lab3/
│
├── 📖 START_HERE.md ⭐ (ÎNCEPE AICI!)
├── 📖 INDEX_FISIERE.md (acest fișier)
│
├── 📋 Rapoarte Executie (CE SĂ POVESTEȘTI)
│   ├── RAPORT_EXECUTIE_PERSOANA2.md ⭐
│   └── RAPORT_EXECUTIE_PERSOANA3.md ⭐
│
├── 📚 Ghiduri Detaliate
│   ├── GHID_PERSOANA2.md
│   ├── GHID_PERSOANA3.md
│   ├── GHID_PERSOANA4.md
│   ├── README.md
│   └── QUICK_REFERENCE.md
│
├── src/
│   ├── data/
│   │   ├── raw/              # Audio brut (Persoana 1)
│   │   ├── processed/        # Segmente WAV (Persoana 1)
│   │   │   ├── v1/ (120)
│   │   │   └── v2/ (74)
│   │   ├── manifests/        # JSONL (Persoana 1 + 2)
│   │   │   ├── individual/
│   │   │   ├── train_manifest.jsonl (155)
│   │   │   ├── val_manifest.jsonl (19)
│   │   │   └── test_manifest.jsonl (20)
│   │   └── docs/             # Documentație
│   │       ├── v1.md (Persoana 1)
│   │       ├── v2.md (Persoana 1)
│   │       ├── DATASET_FINAL_TEMPLATE.md
│   │       ├── RAPORT_PREPROCESARE_TEMPLATE.md
│   │       ├── statistics.json (generat)
│   │       ├── STATISTICI_DATASET.md (generat)
│   │       ├── VERIFICARE_MANUALA.md (generat)
│   │       ├── DATASET_FINAL.md (TU - P2)
│   │       └── RAPORT_PREPROCESARE.md (TU - P2)
│   │
│   ├── scripts/              # Scripturi Persoana 1 + 2
│   │   ├── segment.py (Persoana 1)
│   │   ├── gen_manifests.py (Persoana 1)
│   │   ├── split_manifests.py (Persoana 1)
│   │   ├── check_manifests.py ⭐
│   │   ├── calculate_statistics.py ⭐
│   │   └── validate_transcriptions.py ⭐
│   │
│   └── models/               # Scripturi Persoana 3
│       ├── test_baseline_whisper.py ⭐
│       ├── analyze_errors.py ⭐
│       └── train_nemo.py (opțional)
│
├── results/                  # Output-uri Persoana 3
│   ├── predictions_baseline_whisper.json (generat)
│   ├── error_analysis.csv (generat)
│   ├── RAPORT_MODEL_TEMPLATE.md
│   ├── RAPORT_MODEL.md (TU - P3)
│   └── plots/ (generat)
│       ├── wer_distribution.png
│       ├── length_vs_wer.png
│       └── performance_by_source.png
│
├── models/                   # Modele (dacă ai făcut fine-tuning)
│   └── romanian_asr_finetuned.nemo
│
├── checkpoints/              # Checkpoints antrenare
│
└── requirements.txt          # Dependințe Python
```

---

## 🎯 Workflow Rapid

### Persoana 2:

```
1. START_HERE.md → Înțelege ce să faci
2. python check_manifests.py → Verifică date
3. python calculate_statistics.py → Statistici
4. python validate_transcriptions.py → Validare
5. Completează DATASET_FINAL.md
6. Completează RAPORT_PREPROCESARE.md
7. RAPORT_EXECUTIE_PERSOANA2.md → Pregătire prezentare
```

### Persoana 3:

```
1. START_HERE.md → Înțelege ce să faci
2. python test_baseline_whisper.py → Evaluare
3. python analyze_errors.py → Analiză
4. (Opțional) python train_nemo.py → Fine-tuning
5. Completează RAPORT_MODEL.md
6. RAPORT_EXECUTIE_PERSOANA3.md → Pregătire prezentare
```

---

## 📌 Fișiere NON-esențiale

Acestea POȚI să le ignori (informație suplimentară):

- `run_persoana2.py` - Script helper (opțional)
- `run_persoana3.py` - Script helper (opțional)
- Folderele `.venv/`, `.idea/`, `__pycache__/` - Environment
- `checkpoints/` - Checkpoints antrenare (doar dacă faci fine-tuning)

---

## ⚡ TL;DR (Too Long; Didn't Read)

### Pentru Persoana 2:
1. Citește: `START_HERE.md`
2. Rulează: 3 scripturi din `src/scripts/`
3. Completează: 2 template-uri din `src/data/docs/`
4. Pregătește prezentare: `RAPORT_EXECUTIE_PERSOANA2.md`

### Pentru Persoana 3:
1. Citește: `START_HERE.md`
2. Rulează: 2 scripturi din `src/models/` (3 dacă faci fine-tuning)
3. Completează: 1 template din `results/`
4. Pregătește prezentare: `RAPORT_EXECUTIE_PERSOANA3.md`

---

## 🆘 Am nevoie de ajutor!

**Nu știu de unde să încep?**
→ Citește `START_HERE.md`

**Nu știu ce să spun la prezentare?**
→ Citește `RAPORT_EXECUTIE_PERSOANAXX.md` (XX = 2 sau 3)

**Am întrebări tehnice detaliate?**
→ Citește `GHID_PERSOANAXX.md`

**Vreau overview general?**
→ Citește `README.md`

---

**Index creat**: Aprilie 2026
**Ultima actualizare**: [Data curentă]
