# ⚡ Quick Reference - Ce trebuie să facă fiecare persoană

## 📋 Status Curent Proiect

| Faza | Responsabil | Status | Timp estimat |
|------|------------|--------|--------------|
| 1. Colectare date | Persoana 1 | ✅ COMPLET | - |
| 2. Preprocesare | Persoana 2 | 🔄 VALIDARE | 2-3 ore |
| 3. Model ML | Persoana 3 | ⏳ ÎN AȘTEPTARE | 4-6 ore |
| 4. Raport final | Persoana 4 | ⏳ ÎN AȘTEPTARE | 3-4 ore |

---

## 👤 Persoana 1: Colectare Date (✅ COMPLET)

**Ce s-a făcut**:
- ✅ Descărcat 2 surse audio/video
- ✅ Extragere audio din video
- ✅ Organizare foldere
- ✅ Segmentare automată (194 segmente)

**Fișiere create**:
- `src/data/processed/v1/` (120 segmente)
- `src/data/processed/v2/` (74 segmente)
- `src/scripts/segment.py`

**Nu mai e nevoie de nimic!** ✅

---

## 👤 Persoana 2: Preprocesare + Validare

**Ce s-a făcut deja**:
- ✅ Conversie audio la 16kHz Mono
- ✅ Transcriere cu Whisper
- ✅ Creare manifeste JSONL
- ✅ Split train/val/test
- ✅ Data Cards pentru v1 și v2

**Ce MAI trebuie făcut** (2-3 ore):

### Urgent
1. **Verificare calitate transcrieri** (1 oră)
   ```bash
   python src/scripts/check_manifests.py
   ```
   - Ascultă 10-15 segmente aleatorii
   - Compară cu textul din manifest
   - Notează erorile

2. **Calculare statistici finale** (30 min)
   ```python
   # Rulează script din GHID_PERSOANA2.md
   # pentru calculare:
   # - Total ore audio
   # - Distribuție durate
   # - Acuratețe estimată transcriere
   ```

3. **Creare documente finale** (1 oră)
   - `src/data/docs/DATASET_FINAL.md`
   - `src/data/docs/RAPORT_PREPROCESARE.md`

### Checklist
- [ ] Rulat `check_manifests.py` - toate OK
- [ ] Verificat manual 10-15 transcrieri
- [ ] Calculat statistici (ore totale, acuratețe)
- [ ] Creat `DATASET_FINAL.md`
- [ ] Creat `RAPORT_PREPROCESARE.md`
- [ ] Notificat Persoana 3 că datele sunt gata

**Ghid detaliat**: [GHID_PERSOANA2.md](GHID_PERSOANA2.md)

---

## 👤 Persoana 3: Model ML (⏳ ÎN AȘTEPTARE)

**Când începi**: După ce Persoana 2 termină validarea

**Ce trebuie să faci** (4-6 ore):

### Pregătire (1 oră)
1. **Verificare GPU**
   ```bash
   nvidia-smi
   ```
   - Dacă ai GPU: Perfect pentru fine-tuning
   - Dacă NU ai GPU: Folosește Google Colab sau doar evaluare

2. **Instalare dependințe**
   ```bash
   pip install torch nemo_toolkit[asr] jiwer pandas matplotlib
   ```

### Evaluare Baseline (1-2 ore)
3. **Testare Whisper pe test set**
   ```bash
   python src/models/test_only.py
   ```
   - Obții WER și CER pentru baseline
   - Salvezi rezultate în `results/predictions_baseline.json`

### Fine-Tuning (2-3 ore) - OPȚIONAL dacă ai GPU
4. **Antrenare model NeMo**
   ```bash
   python src/models/train.py
   ```
   - Durează ~30-60 minute
   - Salvează model în `models/romanian_asr_finetuned.nemo`

5. **Evaluare model fine-tuned**
   ```bash
   python src/models/evaluate.py
   ```

### Documentare (1 oră)
6. **Creare raport**
   - `results/RAPORT_MODEL.md`
   - Include: WER, CER, parametri, concluzii

### Checklist
- [ ] Verificat GPU funcțional (sau plan alternativ)
- [ ] Instalat toate dependințele
- [ ] Rulat testare baseline (Whisper)
- [ ] (Opțional) Făcut fine-tuning NeMo
- [ ] Calculat WER/CER pe test set
- [ ] Analizat erorile
- [ ] Creat `RAPORT_MODEL.md`
- [ ] Salvat toate rezultatele în `results/`
- [ ] Notificat Persoana 4 că e gata

**Ghid detaliat**: [GHID_PERSOANA3.md](GHID_PERSOANA3.md)

**Dacă nu ai GPU**: Focalizează-te pe evaluare Whisper baseline. E suficient!

---

## 👤 Persoana 4: Raport Final (⏳ ÎN AȘTEPTARE)

**Când începi**: După ce Persoana 2 și 3 termină

**Ce trebuie să faci** (3-4 ore):

### Colectare Date (30 min)
1. **Adună toate rapoartele**
   - `src/data/docs/RAPORT_PREPROCESARE.md` (de la P2)
   - `results/RAPORT_MODEL.md` (de la P3)
   - `results/predictions.json`, `error_analysis.csv` (de la P3)

### Analiză (1-2 ore)
2. **Calculează comparații**
   - Baseline vs Fine-tuned (dacă există)
   - Performanță pe v1 vs v2
   - Distribuție erori

3. **Creează vizualizări**
   ```python
   # Grafice WER, scatter plots, etc.
   # Vezi scripturi în GHID_PERSOANA4.md
   ```

### Redactare (1-2 ore)
4. **Scrie raportul final**
   - `RAPORT_FINAL.md` (sau LaTeX)
   - Include: Introducere, Dataset, Model, Rezultate, Concluzii

### Prezentare (1 oră)
5. **Pregătește slide-uri**
   - 10-15 slide-uri
   - Demo live (opțional)

### Checklist
- [ ] Colectat toate rapoartele de la P1, P2, P3
- [ ] Calculat metrici comparative
- [ ] Creat grafice și vizualizări
- [ ] Analizat tipuri de erori
- [ ] Scris raportul final complet
- [ ] Pregătit prezentarea (slide-uri)
- [ ] Testat demo (dacă există)
- [ ] Pregătit Q&A

**Ghid detaliat**: [GHID_PERSOANA4.md](GHID_PERSOANA4.md)

---

## 📂 Fișiere Cheie

### Cod și Scripturi
- `src/scripts/segment.py` - Segmentare audio
- `src/scripts/gen_manifests.py` - Transcriere Whisper
- `src/scripts/split_manifests.py` - Split train/val/test
- `src/scripts/check_manifests.py` - Validare
- `src/models/train.py` - Fine-tuning (P3)
- `src/models/evaluate.py` - Evaluare (P3)

### Date
- `src/data/manifests/train_manifest.jsonl` - 155 segmente
- `src/data/manifests/val_manifest.jsonl` - 19 segmente
- `src/data/manifests/test_manifest.jsonl` - 20 segmente

### Documentație
- `README.md` - Overview general
- `GHID_PERSOANA2.md` - Instrucțiuni P2
- `GHID_PERSOANA3.md` - Instrucțiuni P3
- `GHID_PERSOANA4.md` - Instrucțiuni P4
- `QUICK_REFERENCE.md` - Acest document

### Rezultate (generate de P3 și P4)
- `results/predictions.json` - Predicții model
- `results/error_analysis.csv` - Analiză erori
- `results/RAPORT_MODEL.md` - Raport P3
- `RAPORT_FINAL.md` - Raport P4

---

## 🚨 Probleme Comune

### "Nu am GPU pentru antrenare"
**Soluție**:
- Folosește Google Colab (gratuit, cu GPU T4)
- SAU: Focalizează-te doar pe evaluare Whisper (e OK!)

### "Whisper dă erori ciudate"
**Soluție**:
- Normalizează textul (vezi script în GHID_PERSOANA2.md)
- Documentează erorile - e parte din proiect!

### "WER-ul e prea mare (>30%)"
**Soluție**:
- E normal pentru dataset mic!
- Explică de ce în raport (dialect, dataset mic, etc.)

### "Nu am terminat la timp"
**Soluție**:
- Prioritizează: Baseline > Fine-tuning
- Documentează ce ai reușit și de ce nu ai terminat restul

---

## ⏰ Timeline Recomandat

| Zi | Persoana 2 | Persoana 3 | Persoana 4 |
|-----|-----------|-----------|-----------|
| 1 | Validare date | Setup environment | - |
| 2 | Raport preprocesare | Baseline testing | - |
| 3 | ✅ Finalizare | Fine-tuning (opțional) | - |
| 4 | - | Evaluare + raport | Colectare date |
| 5 | - | ✅ Finalizare | Analiză comparativă |
| 6 | - | - | Redactare raport |
| 7 | - | - | Prezentare + ✅ Finalizare |

**Total**: ~2 săptămâni pentru finalizare completă

---

## 📞 Contact Rapid

**Întrebări**:
- Persoana 1: [contactează pentru detalii despre date]
- Persoana 2: [citește GHID_PERSOANA2.md]
- Persoana 3: [citește GHID_PERSOANA3.md]
- Persoana 4: [citește GHID_PERSOANA4.md]

**Probleme tehnice**: Consultă README.md sau profesorul.

---

## ✅ Verificare Rapidă Status

```bash
# Verifică că toate fișierele esențiale există
ls src/data/manifests/*.jsonl          # Ar trebui: 3 fișiere
ls src/data/processed/v1/ | wc -l      # Ar trebui: ~120
ls src/data/processed/v2/ | wc -l      # Ar trebui: ~74
ls src/data/docs/*.md                  # Ar trebui: v1.md, v2.md

# Verifică integritate
python src/scripts/check_manifests.py  # Ar trebui: ✅ toate OK
```

---

**IMPORTANT**: Fiecare persoană trebuie să-și citească ghidul specific ÎNAINTE de a începe!

**Succes echipei! 🚀**
