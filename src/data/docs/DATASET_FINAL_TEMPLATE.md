# 📊 Data Card: Dataset Final ASR Română

**Autor**: Persoana 2
**Data**: [Data curentă]
**Versiune**: 1.0

---

## 1. Sumar General

- **Nume dataset**: UTM-IA-Lab3-RO-ASR
- **Limba**: Română (Republica Moldova)
- **Total ore audio**: [AUTO: din statistics.json] ore
- **Total segmente**: [AUTO: din statistics.json]
- **Surse**: 2 (Ion Creangă + Matematică clasa IV)
- **Diversitate voci**: 2 (1 masculină, 1 feminină)
- **Domenii**: Literatură narativă + Educație matematică
- **Calitate audio**: Înaltă (studio + semi-profesional)

---

## 2. Surse de Date

### 2.1. Sursă v1: Ion Creangă - Amintiri din copilărie

- **Tip conținut**: Narativ, literatură clasică română
- **Vorbitor**: Masculin, narator profesionist
- **Origine**: Audiobook YouTube
- **Durată originală**: 13:05
- **Segmente generate**: [AUTO: din statistics.json pentru v1]
- **Caracteristici lingvistice**:
  - Dialect moldovenesc cu arhaisme
  - Vocabular literar bogat
  - Regionalisme specifice lui Ion Creangă
- **Provocări ASR**:
  - Cuvinte rare și arhaice
  - Expresii regionale
  - Stilul narativ clasic

### 2.2. Sursă v2: Matematică clasa a IV-a

- **Tip conținut**: Educațional, lecție matematică
- **Vorbitor**: Feminin, profesoară
- **Origine**: EducațieOnline.md (YouTube)
- **Durată originală**: 17:14
- **Segmente generate**: [AUTO: din statistics.json pentru v2]
- **Caracteristici lingvistice**:
  - Limbaj didactic structurat
  - Terminologie matematică (înmulțire, factori, produs, etc.)
  - Accent moldovenesc standard educațional
- **Provocări ASR**:
  - Cifre și numere (123 vs "o sută douăzeci și trei")
  - Terminologie tehnică
  - Dicție clară dar ritm didactic specific

---

## 3. Preprocesare Audio

### 3.1. Pipeline de Procesare

1. **Extracție audio** (din video pentru v2)
2. **Standardizare format**:
   - Sample rate: 16.000 Hz
   - Canale: Mono (1 canal)
   - Bit depth: 16-bit
   - Format: WAV (PCM)

3. **Segmentare automată**:
   - Tool: pydub.silence.split_on_silence
   - Parametri:
     - `min_silence_len`: 700ms
     - `silence_thresh`: audio.dBFS - 14
     - `keep_silence`: 400ms
   - Filtru: Doar segmente > 2 secunde

4. **Transcriere**:
   - Model: Whisper large-v3 (OpenAI)
   - Configurare:
     - `beam_size`: 5
     - `language`: ro
     - `device`: cuda (GPU)

### 3.2. Rezultate Preprocesare

- **Total segmente generate**: [AUTO: din statistics.json]
- **Durată medie segment**: [AUTO] secunde
- **Durată minimă**: [AUTO] secunde
- **Durată maximă**: [AUTO] secunde
- **Segmente < 1s**: [AUTO] (vor fi excluse dacă există)
- **Segmente > 15s**: [AUTO] (pot cauza probleme la antrenare)

---

## 4. Distribuție Date

### 4.1. Split Train/Val/Test

[AUTO: Tabel din statistics.json]

| Split | Segmente | Procent | Durată (ore) | Cuvinte |
|-------|----------|---------|--------------|---------|
| Train | [AUTO]   | 80%     | [AUTO]       | [AUTO]  |
| Val   | [AUTO]   | 10%     | [AUTO]       | [AUTO]  |
| Test  | [AUTO]   | 10%     | [AUTO]       | [AUTO]  |

**Metodă split**:
- Randomizare completă (shuffle)
- Împărțire 80/10/10
- Fără stratificare pe vorbitori (dataset mic)

### 4.2. Distribuție pe Surse

[AUTO: Tabel din statistics.json]

| Sursă | Segmente | Durată (min) | Procent total |
|-------|----------|--------------|---------------|
| v1    | [AUTO]   | [AUTO]       | [AUTO]%       |
| v2    | [AUTO]   | [AUTO]       | [AUTO]%       |

---

## 5. Calitate Transcrieri

### 5.1. Verificare Manuală

- **Segmente verificate**: [MANUAL: din VERIFICARE_MANUALA.md]
- **Acuratețe estimată**: [MANUAL]%
- **Segmente complet corecte**: [MANUAL] / 15

### 5.2. Tipuri de Erori Identificate

[MANUAL: Completează pe baza verificării]

1. **Diacritice** ([X] segmente afectate):
   - Exemplu: "împărțire" → "impartire"
   - Impact: [scăzut/mediu/ridicat]

2. **Regionalisme/Arhaisme** ([X] segmente):
   - Exemplu: [pune exemple concrete]
   - Impact: [scăzut/mediu/ridicat]

3. **Cifre și Numere** ([X] segmente):
   - Exemplu: "492" vs "patru sute nouăzeci și doi"
   - Impact: [scăzut/mediu/ridicat]

4. **Omisiuni** ([X] segmente):
   - Cuvinte complet lipsă
   - Impact: [scăzut/mediu/ridicat]

5. **Alte erori**: [descrie]

### 5.3. Evaluare Generală

[MANUAL: Scrie o evaluare de 2-3 paragrafe despre calitatea generală]

Calitatea transcrierii cu Whisper large-v3 este [excelentă/bună/acceptabilă] pentru majoritatea segmentelor. Principalele provocări sunt...

---

## 6. Caracteristici Lingvistice

### 6.1. Statistici Text

- **Total cuvinte**: [AUTO: din statistics.json]
- **Total caractere**: [AUTO: din statistics.json]
- **Cuvinte medii/segment**: [AUTO]
- **Vocabular unic estimat**: [OPȚIONAL: calculează dacă ai timp]

### 6.2. Diversitate

**Vorbitori**:
- 2 vorbitori (1M, 1F)
- Accent: Moldovenesc standard + variante regionale

**Domenii**:
- Literatură narativă
- Educație (matematică)

**Limitări diversitate**:
- Lipsă conversații spontane
- Lipsă zgomot de fundal
- Lipsă vorbitori multipli
- Context formal (nu casual)

---

## 7. Format Date

### 7.1. Structura Fișierelor

```
src/data/
├── processed/
│   ├── v1/              # 120 segmente WAV
│   └── v2/              # 74 segmente WAV
└── manifests/
    ├── train_manifest.jsonl
    ├── val_manifest.jsonl
    └── test_manifest.jsonl
```

### 7.2. Format Manifest (JSONL)

Fiecare linie conține un obiect JSON:

```json
{
  "audio_filepath": "src/data/processed/v1/v1_seg_001.wav",
  "duration": 4.32,
  "text": "Acum, când știm lungimea dantelei, putem afla costul ei."
}
```

**Câmpuri**:
- `audio_filepath`: Cale relativă la fișierul WAV
- `duration`: Durată în secunde (float)
- `text`: Transcriere în limba română

---

## 8. Limitări și Considerații

### 8.1. Limitări Dataset

1. **Volum mic**:
   - Total ~30 minute audio
   - Ideal pentru ASR: >10 ore
   - Risc de overfitting la fine-tuning

2. **Diversitate limitată**:
   - Doar 2 vorbitori
   - Doar 2 domenii tematice
   - Lipsă variație contextuală

3. **Calitate transcriere**:
   - Transcrieri automate (Whisper)
   - Acuratețe estimată: [X]%
   - Erori posibile în ground truth

4. **Distribuție dezechilibrată**:
   - v1 și v2 au lungimi diferite
   - Posibil bias către stilul didactic (v2 e mai lung)

### 8.2. Cazuri de Utilizare Recomandate

✅ **Potrivit pentru**:
- Fine-tuning pe accent moldovenesc
- Testare robustețe ASR pe dialect
- Evaluare performanță pe terminologie educațională
- Benchmark pentru ASR educațional românesc

❌ **NU este potrivit pentru**:
- Antrenare ASR from scratch
- Generalizare pe toate domeniile
- Conversații spontane
- Condiții zgomot de fundal

---

## 9. Licență și Atribuire

- **Licență**: Educațională (doar pentru Lab UTM)
- **Surse**: Materiale publice (YouTube, domeniu public)
- **Restricții**: Nu pentru uz comercial
- **Atribuire**:
  - v1: Audiobook Ion Creangă (domeniu public)
  - v2: EducațieOnline.md (resurse educaționale deschise)

---

## 10. Contact și Întreținere

- **Creator dataset**: Echipa Lab 3 UTM
- **Persoana 1**: Colectare date - [Nume]
- **Persoana 2**: Preprocesare și validare - [Nume]
- **Data creare**: Martie-Aprilie 2026
- **Versiune**: 1.0

---

## 11. Changelog

| Versiune | Data | Modificări |
|----------|------|------------|
| 1.0 | [Data] | Release inițial - 194 segmente, 2 surse |

---

## 12. Referințe

[1] OpenAI Whisper: https://github.com/openai/whisper
[2] pydub Documentation: https://github.com/jiaaro/pydub
[3] Ion Creangă - Amintiri din copilărie (text original)
[4] EducațieOnline.md: https://educatieonline.md/

---

**Document generat**: [Data]
**Autor**: Persoana 2 - [Nume]
**Pentru proiect**: Lucrare de Laborator Nr. 3 - ASR Limba Română

---

## 📝 INSTRUCȚIUNI COMPLETARE:

1. Rulează `python src/scripts/calculate_statistics.py`
2. Copiază valorile din `statistics.json` în secțiunile marcate [AUTO]
3. Completează secțiunile [MANUAL] pe baza verificării tale
4. Șterge această secțiune de instrucțiuni la final
