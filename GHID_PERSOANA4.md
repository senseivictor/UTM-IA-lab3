# 📊 Ghid pentru Persoana 4: Evaluare + Raport Final + Prezentare

## 🎯 Responsabilități

Ca Persoana 4, te ocupi de:
- Compilarea rezultatelor de la toate persoanele
- Calculul și analiza rezultatelor finale
- Compararea cu baseline și alte modele
- Redactarea raportului final
- Pregătirea prezentării pentru laborator

**Notă**: Acest rol necesită abilități de sinteză, analiză critică și comunicare.

---

## 📋 Input-uri de la Echipă

### De la Persoana 1
- ✅ Dataset brut organizat
- ✅ Lista surselor și proveniența datelor

### De la Persoana 2
- Data Cards complete (`src/data/docs/v1.md`, `v2.md`, `DATASET_FINAL.md`)
- Raport preprocesare (`src/data/docs/RAPORT_PREPROCESARE.md`)
- Statistici dataset (total ore, distribuție, calitate)
- Liste de erori identificate în transcrieri

### De la Persoana 3
- Model antrenat (`models/romanian_asr_finetuned.nemo`)
- Rezultate evaluare (`results/predictions.json`)
- Metrici WER/CER pe test set
- Analiză erori (`results/error_analysis.csv`)
- Raport model (`results/RAPORT_MODEL.md`)
- Parametri de antrenare și configurații

---

## 🔍 Sarcini Principale

### Pas 1: Colectare și Verificare Date

Verifică că ai primit toate fișierele necesare:

```bash
# Checklist
[ ] src/data/docs/DATASET_FINAL.md
[ ] src/data/docs/RAPORT_PREPROCESARE.md
[ ] results/RAPORT_MODEL.md
[ ] results/predictions.json
[ ] results/error_analysis.csv
[ ] models/romanian_asr_finetuned.nemo (dacă există)
```

### Pas 2: Analiză Comparativă

**Creează tabel comparativ**:

| Aspect | Baseline (Whisper) | Fine-tuned (NeMo) | Diferență |
|--------|-------------------|-------------------|-----------|
| WER (%) | [din RAPORT_MODEL] | [din RAPORT_MODEL] | [calc] |
| CER (%) | [din RAPORT_MODEL] | [din RAPORT_MODEL] | [calc] |
| Timp inferență/segment | [ms] | [ms] | [calc] |
| Memorie GPU necesară | [MB] | [MB] | [calc] |

**Script pentru comparații**:

```python
import json
import pandas as pd
from jiwer import wer, cer

def compare_models(predictions_baseline, predictions_finetuned, ground_truth_manifest):
    # Citește ground truth
    with open(ground_truth_manifest, 'r', encoding='utf-8') as f:
        ground_truths = [json.loads(line)['text'] for line in f]

    # Citește predicții
    with open(predictions_baseline, 'r', encoding='utf-8') as f:
        baseline_preds = [item['prediction'] for item in json.load(f)]

    with open(predictions_finetuned, 'r', encoding='utf-8') as f:
        finetuned_preds = [item['prediction'] for item in json.load(f)]

    # Calculează metrici
    wer_baseline = wer(ground_truths, baseline_preds) * 100
    wer_finetuned = wer(ground_truths, finetuned_preds) * 100

    cer_baseline = cer(ground_truths, baseline_preds) * 100
    cer_finetuned = cer(ground_truths, finetuned_preds) * 100

    print(f"📊 Comparație Modele:")
    print(f"\n{'Metrică':<20} {'Baseline':<15} {'Fine-tuned':<15} {'Diferență':<15}")
    print("-" * 65)
    print(f"{'WER (%)':<20} {wer_baseline:<15.2f} {wer_finetuned:<15.2f} {wer_finetuned - wer_baseline:<+15.2f}")
    print(f"{'CER (%)':<20} {cer_baseline:<15.2f} {cer_finetuned:<15.2f} {cer_finetuned - cer_baseline:<+15.2f}")

    return {
        'wer_baseline': wer_baseline,
        'wer_finetuned': wer_finetuned,
        'cer_baseline': cer_baseline,
        'cer_finetuned': cer_finetuned
    }

# Rulează comparația
# results = compare_models(
#     'results/predictions_baseline.json',
#     'results/predictions_finetuned.json',
#     'src/data/manifests/test_manifest.jsonl'
# )
```

### Pas 3: Analiză Detaliată Erori

**Identifică categorii de erori**:

```python
import json
import pandas as pd
from collections import Counter

def categorize_errors(error_analysis_csv):
    df = pd.read_csv(error_analysis_csv)

    # Filtrează doar segmentele cu erori semnificative (WER > 20%)
    high_error = df[df['wer'] > 20]

    print(f"📊 Analiză Erori:\n")
    print(f"Total segmente: {len(df)}")
    print(f"Segmente cu WER > 20%: {len(high_error)} ({len(high_error)/len(df)*100:.1f}%)")
    print(f"\nTop 5 cele mai problematice:\n")

    for idx, row in high_error.head(5).iterrows():
        print(f"{idx+1}. {row['audio']} - WER: {row['wer']:.1f}%")
        print(f"   GT:   {row['ground_truth'][:60]}...")
        print(f"   PRED: {row['prediction'][:60]}...")
        print()

    # Analiză lungime vs eroare
    import matplotlib.pyplot as plt

    plt.figure(figsize=(10, 6))
    plt.scatter(df['length'], df['wer'], alpha=0.6)
    plt.xlabel('Lungime text (cuvinte)')
    plt.ylabel('WER (%)')
    plt.title('Corelație Lungime vs Rata Eroare')
    plt.savefig('results/length_vs_wer.png', dpi=300)
    print("✅ Grafic salvat: results/length_vs_wer.png")

# Rulează
# categorize_errors('results/error_analysis.csv')
```

### Pas 4: Creează Vizualizări

**Grafice recomandate**:

1. **Distribuție WER**
```python
import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('results/error_analysis.csv')

plt.figure(figsize=(10, 6))
plt.hist(df['wer'], bins=20, edgecolor='black', alpha=0.7)
plt.xlabel('WER (%)')
plt.ylabel('Număr segmente')
plt.title('Distribuție Word Error Rate')
plt.axvline(df['wer'].mean(), color='red', linestyle='--', label=f'Medie: {df["wer"].mean():.1f}%')
plt.legend()
plt.savefig('results/wer_distribution.png', dpi=300)
plt.close()
```

2. **Comparație pe surse (v1 vs v2)**
```python
# Presupunem că audio_filepath conține "v1" sau "v2"
df['source'] = df['audio'].apply(lambda x: 'v1' if 'v1' in x else 'v2')

avg_wer_by_source = df.groupby('source')['wer'].mean()

plt.figure(figsize=(8, 6))
avg_wer_by_source.plot(kind='bar', color=['#1f77b4', '#ff7f0e'])
plt.xlabel('Sursă')
plt.ylabel('WER Mediu (%)')
plt.title('Performanță pe Surse')
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig('results/performance_by_source.png', dpi=300)
plt.close()
```

### Pas 5: Redactare Raport Final

**Template Raport** (`RAPORT_FINAL.md` sau LaTeX):

```markdown
# Raport Final: Recunoașterea Vorbirii - ASR Limba Română
**Lucrare de Laborator Nr. 3 - Inteligență Artificială**
**Universitatea Tehnică a Moldovei**

**Echipa**:
- Persoana 1: [Nume] - Colectare Date
- Persoana 2: [Nume] - Preprocesare
- Persoana 3: [Nume] - Model ML
- Persoana 4: [Nume] - Evaluare și Raport

**Data**: Aprilie 2026

---

## 1. Introducere

### 1.1. Context
Dezvoltarea unui sistem ASR pentru limba română folosind materiale educaționale din tezaurul național.

### 1.2. Obiective
- Crearea unui dataset audio-text pentru limba română
- Evaluarea modelelor ASR existente (Whisper, RobinASR)
- Fine-tuning pe date locale (Republica Moldova)
- Analiza performanței și limitărilor

### 1.3. Motivație
Majoritatea modelelor ASR sunt antrenate pe accent românesc standard. Aceste teste evaluează adaptarea la dialectul moldovenesc și context educațional.

---

## 2. Dataset

### 2.1. Surse de Date
[Preia din RAPORT_PREPROCESARE.md]

| Sursă | Tip | Vorbitor | Durată | Segmente |
|-------|-----|----------|--------|----------|
| v1 - Ion Creangă | Narativ | M | 13:05 | 120 |
| v2 - Matematică IV | Didactic | F | 17:14 | 74 |
| **TOTAL** | - | 2 | ~30 min | **194** |

### 2.2. Preprocesare
- Standardizare: 16kHz, Mono, 16-bit WAV
- Segmentare automată pe pauze (>700ms)
- Transcriere: Whisper large-v3
- Split: 80% train, 10% val, 10% test

### 2.3. Caracteristici Lingvistice
- Dialect: Moldovenesc standard + arhaisme (v1)
- Provocări: Regionalisme, terminologie matematică
- Calitate: Înaltă (studio + semi-profesional)

### 2.4. Limitări Dataset
- Volum mic (< 1 oră vs ideal >10 ore)
- Diversitate limitată (2 vorbitori, 2 domenii)
- Posibile erori în transcrierile Whisper

---

## 3. Metodologie

### 3.1. Arhitectura Modelului
[Preia din RAPORT_MODEL.md]

**Model selectat**: [ex: NVIDIA NeMo Conformer / RobinASR]
**Motivare**: [de ce s-a ales acest model]

**Configurare**:
- Encoder: [detalii]
- Decoder: [detalii]
- Parametri: [număr parametri]

### 3.2. Antrenare
[Dacă s-a făcut fine-tuning]

- **Optimizer**: AdamW
- **Learning Rate**: 0.0001
- **Batch Size**: 8
- **Epoci**: 20
- **GPU**: [model GPU]
- **Timp antrenare**: [minute]

### 3.3. Baseline
Pentru comparație, s-a folosit **Whisper large-v3** fără fine-tuning.

---

## 4. Rezultate

### 4.1. Metrici Principale

| Model | WER (%) | CER (%) | Timp/segment |
|-------|---------|---------|--------------|
| Whisper Baseline | [X.X] | [X.X] | [X]ms |
| [Fine-tuned] | [Y.Y] | [Y.Y] | [Y]ms |
| **Diferență** | [±Z.Z] | [±Z.Z] | [±Z]ms |

**Interpretare**:
- WER < 10%: Excelent
- WER 10-20%: Bun
- WER 20-30%: Acceptabil
- WER > 30%: Slab

**Rezultatul nostru**: [interpretare]

### 4.2. Analiză pe Surse

| Sursă | WER Baseline | WER Fine-tuned | Observații |
|-------|-------------|---------------|------------|
| v1 (Narativ) | [X]% | [Y]% | [ex: Mai multe erori pe regionalisme] |
| v2 (Didactic) | [X]% | [Y]% | [ex: Bună acuratețe pe terminologie] |

### 4.3. Tipuri de Erori Comune

**Top 3 categorii**:
1. **Diacritice** (ă/a, â/a, î/i, ș/s, ț/t)
   - Exemplu: "împărțire" → "impartire"
   - Frecvență: [X]% din erori

2. **Regionalisme/Arhaisme**
   - Exemplu: "zăluavra" → "zaluăvra" (greșit recunoscut)
   - Frecvență: [Y]% din erori

3. **Cifre și Numere**
   - Exemplu: "123" vs "o sută douăzeci și trei"
   - Frecvență: [Z]% din erori

### 4.4. Cele mai problematice segmente

[Include top 3-5 cu explicații]

---

## 5. Discuții

### 5.1. Comparație cu Literatura
- Whisper large-v3 pe română standard: WER ~5-10% (literatură)
- Rezultatul nostru: WER [X]%
- **Explicație diferenței**: [dataset mic, dialect, domeniu specific]

### 5.2. Impact Fine-Tuning
[Dacă s-a făcut]
- Îmbunătățire: [±X]% WER
- Concluzii: [overfit / îmbunătățire / neutru]

### 5.3. Provocări Identificate
1. **Volumul mic de date**: Risc de overfit
2. **Diversitate limitată**: Generalizare slabă
3. **Transcrieri imperfecte**: Erori propagate din Whisper

---

## 6. Concluzii

### 6.1. Obiective Îndeplinite
- [x] Dataset creat și documentat
- [x] Model evaluat pe date locale
- [x] Analiză performanță și limitări
- [x] Documentație completă

### 6.2. Învățăminte
1. [ex: Whisper e suficient de bun pentru multe cazuri]
2. [ex: Fine-tuning necesită mai multe date]
3. [ex: Dialectul influențează performanța]

### 6.3. Îmbunătățiri Viitoare
1. **Extindere dataset**: >10 ore audio, >10 vorbitori
2. **Diversificare domenii**: Știri, conversații, interviuri
3. **Corecție manuală transcrieri**: Îmbunătățire ground truth
4. **Data augmentation**: Speed, noise, reverb
5. **Comparații multiple modele**: RobinASR, Vosk, Kaldi

---

## 7. Referințe

[1] OpenAI. "Whisper: Robust Speech Recognition via Large-Scale Weak Supervision", 2022.
[2] RACAI. "RobinASR: Romanian Speech Recognition", GitHub, 2023.
[3] NVIDIA. "NeMo: Neural Modules for Conversational AI", 2024.
[4] [Alte surse relevante]

---

## Anexe

### A. Structura Proiectului
[Diagrama folderelor]

### B. Exemple Predicții
[5-10 exemple cu GT vs PRED]

### C. Configurații Complete
[Config files, hyperparametri]

---

**Mulțumiri**: Profesorului [Nume] pentru îndrumare și colegilor de echipă.
```

---

## 📊 Pregătire Prezentare

### Slide-uri Recomandate (10-15 minute)

1. **Titlu** (1 slide)
   - Titlu proiect
   - Echipă
   - Data

2. **Introducere** (2 slides)
   - Context și motivație
   - Obiective

3. **Dataset** (2-3 slides)
   - Surse
   - Proces preprocesare
   - Statistici (cu grafice)

4. **Model și Metodologie** (2 slides)
   - Arhitectură
   - Parametri antrenare

5. **Rezultate** (3-4 slides)
   - Tabel comparativ WER/CER
   - Grafice (distribuție WER, performanță pe surse)
   - Exemple predicții (bune și rele)

6. **Analiză Erori** (1-2 slides)
   - Top categorii erori
   - Cele mai problematice segmente

7. **Concluzii** (1 slide)
   - Rezumat
   - Învățăminte
   - Îmbunătățiri viitoare

8. **Demo Live** (opțional, 2 minute)
   - Transcrie un segment audio live
   - Arată codul

### Script Prezentare (template)

```
"Bună ziua, sunt [Nume] și voi prezenta rezultatele proiectului nostru de ASR pentru limba română.

[SLIDE 1 - Titlu]
Echipa noastră a fost formată din 4 persoane...

[SLIDE 2 - Context]
Am pornit de la problema că majoritatea modelelor ASR sunt antrenate pe accent românesc standard, iar noi am vrut să testăm pe dialect moldovenesc...

[SLIDE 3-4 - Dataset]
Am colectat 2 surse: Ion Creangă pentru narativ și Matematică pentru didactic. În total, 30 de minute, 194 segmente...

[SLIDE 5-6 - Model]
Am folosit [model] pentru că... Parametrii de antrenare au fost...

[SLIDE 7-10 - Rezultate]
Rezultatele noastre arată un WER de [X]%, comparativ cu baseline de [Y]%. Iată graficele...

[SLIDE 11 - Erori]
Am identificat 3 categorii principale de erori: diacritice, regionalisme și cifre...

[SLIDE 12 - Concluzii]
În concluzie, am reușit să... Învățăturile principale sunt... Pentru viitor, recomandăm...

Mulțumesc! Întrebări?"
```

---

## ✅ Checklist Final Persoana 4

- [ ] Am colectat toate rapoartele de la Persoana 1, 2, 3
- [ ] Am verificat integritatea datelor (toate fișierele există)
- [ ] Am calculat metrici comparative (baseline vs fine-tuned)
- [ ] Am analizat distribuția erorilor
- [ ] Am creat vizualizări (grafice WER, scatter plots, etc.)
- [ ] Am identificat categorii de erori comune
- [ ] Am redactat raportul final complet
- [ ] Am pregătit slide-urile pentru prezentare
- [ ] Am testat demo-ul live (dacă există)
- [ ] Am pregătit răspunsuri la întrebări posibile

---

## 📚 Resurse Utile

- [Markdown to PDF](https://www.markdowntopdf.com/)
- [LaTeX Overleaf](https://www.overleaf.com/) pentru raport academic
- [Google Slides](https://slides.google.com/) sau PowerPoint
- [Matplotlib Gallery](https://matplotlib.org/stable/gallery/index.html) pentru idei grafice

---

## 🆘 Întrebări Frecvente

**Î: Ce fac dacă Persoana 3 nu a terminat fine-tuning-ul?**
R: Focalizează-te pe evaluarea baseline (Whisper). Raportează că fine-tuning nu a fost fezabil din cauza [lipsă GPU/timp/dataset mic].

**Î: WER-ul nostru e mai mare decât în literatură. E normal?**
R: Da! Dataset mic + dialect + domeniu specific = WER mai mare. Documentează de ce.

**Î: Cum compar cu alte modele dacă nu am acces?**
R: Citează rezultate din papers (ex: "Whisper large-v3 raportează WER de 5% pe LibriSpeech, dar noi avem [X]% pe datele noastre din cauza...").

---

**Succes cu raportul și prezentarea! Acest rol e crucial pentru vizibilitatea muncii echipei. 📊**
