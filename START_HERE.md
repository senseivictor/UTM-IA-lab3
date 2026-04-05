# 🚀 START HERE - Ghid Rapid pentru Persoana 2 și 3

## 📋 Overview

Această documentație conține:
- ✅ Cod complet pentru Persoana 2 și 3
- ✅ Template-uri pentru rapoarte
- ✅ Rapoarte de executie (ce să povestești)

---

## 👤 PERSOANA 2 - Preprocesare și Validare

### Ce trebuie să faci (ordine):

#### 1. Verificare Integritate (5 min)
```bash
python src/scripts/check_manifests.py
```
✅ Verifică că toate fișierele audio există

#### 2. Calculare Statistici (5 min)
```bash
python src/scripts/calculate_statistics.py
```
✅ Generează statistici despre dataset

#### 3. Validare Manuală (45-60 min)
```bash
python src/scripts/validate_transcriptions.py
```
✅ Selectează 15 segmente aleatorii
✅ Deschide `src/data/docs/VERIFICARE_MANUALA.md`
✅ Pentru fiecare segment:
   - Ascultă audio
   - Compară cu text
   - Notează erori

#### 4. Creare Documentație (45-60 min)

a) **DATASET_FINAL.md**:
- Copiază `src/data/docs/DATASET_FINAL_TEMPLATE.md` → `DATASET_FINAL.md`
- Completează secțiunile [AUTO] din `statistics.json`
- Completează secțiunile [MANUAL] cu rezultatele verificării
- Șterge instrucțiunile de la final

b) **RAPORT_PREPROCESARE.md**:
- Copiază `src/data/docs/RAPORT_PREPROCESARE_TEMPLATE.md` → `RAPORT_PREPROCESARE.md`
- Completează [AUTO] și [MANUAL]
- Șterge instrucțiunile de la final

### Ce să spui la prezentare:

📖 Citește: `RAPORT_EXECUTIE_PERSOANA2.md`
- Conține tot ce trebuie să povestești
- Script pentru prezentare
- Răspunsuri la întrebări

---

## 👤 PERSOANA 3 - Model ML + Evaluare

### Instalare Dependințe

```bash
# Obligatoriu pentru toți:
pip install faster-whisper jiwer pandas matplotlib

# Opțional (doar pentru fine-tuning cu GPU):
# pip install torch --index-url https://download.pytorch.org/whl/cu121
# pip install nemo_toolkit[asr]
```

### Ce trebuie să faci (ordine):

#### 1. Evaluare Baseline Whisper (30-60 min)
```bash
python src/models/test_baseline_whisper.py
```
✅ Evaluează Whisper large-v3 pe test set
✅ Calculează WER și CER
✅ Salvează în `results/predictions_baseline_whisper.json`

⏱️ Timp:
- Cu GPU: ~5-10 minute
- Cu CPU: ~20-30 minute

#### 2. Analiză Erori (10 min)
```bash
python src/models/analyze_errors.py
```
✅ Calculează WER per segment
✅ Identifică tipuri de erori
✅ Generează 3 grafice PNG
✅ Salvează `error_analysis.csv`

#### 3. Fine-Tuning NeMo - OPȚIONAL (60-120 min)

⚠️ **Sari peste dacă:**
- Nu ai GPU NVIDIA
- Nu ai timp
- Baseline-ul e suficient de bun

✅ **Dacă vrei să încerci:**
```bash
python src/models/train_nemo.py
```
- Necesită GPU cu minim 8GB VRAM
- Durează ~30-60 minute
- Risc overfit pe dataset mic!

#### 4. Creare Documentație (30-45 min)

**RAPORT_MODEL.md**:
- Copiază `results/RAPORT_MODEL_TEMPLATE.md` → `RAPORT_MODEL.md`
- Completează [AUTO] din JSON-uri
- Completează [MANUAL] cu analizele tale
- Include graficele
- Șterge instrucțiunile de la final

### Ce să spui la prezentare:

📖 Citește: `RAPORT_EXECUTIE_PERSOANA3.md`
- Conține tot ce trebuie să povestești
- Script pentru prezentare
- Răspunsuri la întrebări
- Metrici de raportat

---

## 📊 Metrici Importante

### Pentru Persoana 2:
- Total segmente: 194
- Total durată: ~30 min (0.5h)
- Train/Val/Test: 155/19/20
- Acuratețe transcriere: ~[X]% (din validare)

### Pentru Persoana 3:
- WER (Word Error Rate): [X]%
- CER (Character Error Rate): [X]%
- Segmente perfect transcrise: [X]/20
- Timp mediu inferență: [X]s

---

## 📁 Fișiere Generate

### Persoana 2:
```
src/data/docs/
├── statistics.json
├── STATISTICI_DATASET.md
├── VERIFICARE_MANUALA.md
├── DATASET_FINAL.md
└── RAPORT_PREPROCESARE.md
```

### Persoana 3:
```
results/
├── predictions_baseline_whisper.json
├── error_analysis.csv
├── RAPORT_MODEL.md
└── plots/
    ├── wer_distribution.png
    ├── length_vs_wer.png
    └── performance_by_source.png
```

---

## ⏱️ Timp Estimat

| Persoană | Task | Timp |
|----------|------|------|
| 2 | Verificare + Statistici | 10 min |
| 2 | Validare manuală | 45-60 min |
| 2 | Documentație | 45-60 min |
| **2 TOTAL** | | **2-3 ore** |
| 3 | Baseline Whisper | 30-60 min |
| 3 | Analiză erori | 10 min |
| 3 | Documentație | 30-45 min |
| **3 TOTAL (fără fine-tuning)** | | **1.5-2 ore** |
| 3 | Fine-tuning (opțional) | +60-120 min |

---

## ❓ Întrebări Frecvente

**Î: Am nevoie de GPU?**
- Persoana 2: NU (opțional pentru transcriere, dar asta deja s-a făcut)
- Persoana 3: NU pentru baseline (recomandat), DA pentru fine-tuning

**Î: Ce fac dacă nu am GPU?**
- Persoana 3: Rulează baseline pe CPU (mai lent dar funcționează)
- SAU: Folosește Google Colab (gratuit cu GPU)

**Î: E obligatoriu fine-tuning-ul?**
- NU! Baseline Whisper e suficient pentru proiect.
- Fine-tuning e opțional și riscant pe dataset mic.

**Î: Cât de lung trebuie să fie raportul?**
- Persoana 2: ~8-12 pagini (cu template-uri)
- Persoana 3: ~10-15 pagini (cu grafice)

**Î: Ce fac dacă WER-ul e mare (>30%)?**
- E normal pentru dataset mic + dialect specific
- Explică în raport: accent moldovenesc, regionalisme, ground truth imperfect
- Nu e o problemă dacă documentezi bine!

---

## 📚 Resurse Complete

| Document | Descriere |
|----------|-----------|
| `GHID_PERSOANA2.md` | Ghid detaliat Persoana 2 |
| `GHID_PERSOANA3.md` | Ghid detaliat Persoana 3 |
| `RAPORT_EXECUTIE_PERSOANA2.md` | ⭐ CE SĂ POVESTEȘTI - P2 |
| `RAPORT_EXECUTIE_PERSOANA3.md` | ⭐ CE SĂ POVESTEȘTI - P3 |
| `README.md` | Overview general proiect |
| `QUICK_REFERENCE.md` | Referință rapidă |

---

## ✅ Checklist Final

### Persoana 2:
- [ ] Rulat `check_manifests.py`
- [ ] Rulat `calculate_statistics.py`
- [ ] Rulat `validate_transcriptions.py`
- [ ] Verificat manual 15 segmente
- [ ] Creat `DATASET_FINAL.md`
- [ ] Creat `RAPORT_PREPROCESARE.md`
- [ ] Citit `RAPORT_EXECUTIE_PERSOANA2.md`

### Persoana 3:
- [ ] Instalat dependințe
- [ ] Rulat `test_baseline_whisper.py`
- [ ] Rulat `analyze_errors.py`
- [ ] (Opțional) Rulat `train_nemo.py`
- [ ] Creat `RAPORT_MODEL.md`
- [ ] Verificat că graficele sunt generate
- [ ] Citit `RAPORT_EXECUTIE_PERSOANA3.md`

---

## 🆘 Ajutor

**Probleme tehnice?**
- Consultă ghidurile detaliate (GHID_PERSOANA2.md sau GHID_PERSOANA3.md)
- Verifică README.md
- Întreabă profesorul sau colegii

**Nu știi ce să spui la prezentare?**
- Citește RAPORT_EXECUTIE_PERSOANAXX.md
- Conține script complet și răspunsuri la întrebări

---

**IMPORTANT**: Fiecare persoană trebuie să citească RAPORT_EXECUTIE_PERSOANAXX.md înainte de prezentare!

**Succes! 🚀**
