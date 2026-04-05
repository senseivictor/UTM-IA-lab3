# 🤖 Ghid pentru Persoana 3: Model ML + Antrenare + Evaluare

## 🎯 Responsabilități

Ca Persoana 3, te ocupi de:
- Alegerea și configurarea modelului ASR (RobinASR)
- Fine-tuning sau testare pe dataset-ul pregătit
- Evaluarea performanței modelului
- Documentarea rezultatelor și parametrilor

**IMPORTANT**: Această persoană ar trebui să aibă un computer cu GPU NVIDIA (CUDA) pentru antrenare eficientă.

---

## 📋 Pregătire Mediu de Lucru

### Pas 1: Verificare GPU

```bash
# Verifică dacă ai GPU NVIDIA
nvidia-smi

# Ar trebui să vezi ceva de genul:
# +-----------------------------------------------------------------------------+
# | NVIDIA-SMI 535.x.x    Driver Version: 535.x.x    CUDA Version: 12.x       |
# ...
```

Dacă nu ai GPU:
- Poți folosi Google Colab (gratuit, cu GPU T4)
- Sau Azure/AWS cu GPU (cost)
- Sau rulează doar inferență (testare) pe CPU (mai lent)

### Pas 2: Instalare Dependințe

**Creare environment Python**:
```bash
# Creează environment (dacă nu există)
python -m venv .venv

# Activează
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Upgrade pip
python -m pip install --upgrade pip
```

**Instalare librării necesare**:
```bash
# PyTorch cu CUDA support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# NeMo pentru ASR (framework de la NVIDIA)
pip install nemo_toolkit[asr]

# Librării utile pentru evaluare
pip install jiwer  # pentru WER/CER
pip install pandas matplotlib  # pentru vizualizări
pip install soundfile librosa  # pentru audio

# Salvează requirements
pip freeze > requirements_model.txt
```

**Verificare instalare**:
```python
import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")

import nemo
print(f"NeMo version: {nemo.__version__}")
```

---

## 🔧 Opțiuni pentru Model ASR

Ai 3 opțiuni principale:

### Opțiunea 1: RobinASR (RECOMANDAT pentru proiect)

**Avantaje**:
- Pre-antrenat pe limba română
- Performanță bună pe accent moldovenesc
- API REST disponibil pentru testare rapidă

**Pași**:

#### A. Testare cu API (fără GPU)
```python
import requests
import json

def test_robin_api(audio_path):
    url = "https://relate.racai.ro/index.php?path=robin/asr"

    with open(audio_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(url, files=files)

    if response.status_code == 200:
        return response.json()
    else:
        return {"error": f"Status {response.status_code}"}

# Test pe un segment
result = test_robin_api("src/data/processed/v1/v1_seg_001.wav")
print(json.dumps(result, indent=2, ensure_ascii=False))
```

#### B. Instalare locală (pentru fine-tuning)
```bash
# Clone repository
git clone https://github.com/racai-ai/RobinASR.git
cd RobinASR

# Instalează dependințe
pip install -r requirements.txt

# Download model pre-antrenat
# Urmează instrucțiunile din README.md
```

**Limitare**: RobinASR poate să nu aibă documentație detaliată pentru fine-tuning. În acest caz, folosește Opțiunea 2.

### Opțiunea 2: NVIDIA NeMo Conformer (FLEXIBIL)

**Avantaje**:
- Framework profesional, bine documentat
- Suportă fine-tuning ușor
- Multe modele pre-antrenate

**Pași**:

```python
import nemo.collections.asr as nemo_asr

# Încarcă model pre-antrenat (multilingual)
model = nemo_asr.models.EncDecCTCModel.from_pretrained("stt_multilingual_fastconformer_hybrid_large_pc")

# Sau un model mai mic pentru testare rapidă
# model = nemo_asr.models.EncDecCTCModel.from_pretrained("stt_en_conformer_ctc_small")
```

### Opțiunea 3: Whisper (SIMPLU, dar fără fine-tuning direct)

**Avantaje**:
- Foarte precis
- Suportă română nativ
- Deja folosit pentru transcriere

**Limitare**: Fine-tuning pe Whisper necesită Hugging Face Transformers (mai complex).

---

## 🚀 Workflow de Lucru - Opțiunea NeMo (RECOMANDAT)

### Pas 1: Configurare Model pentru Fine-Tuning

**Fișier**: `src/models/train_config.yaml`

```yaml
# Config simplificat pentru NeMo ASR fine-tuning
name: "Romanian-ASR-FineTuning"

model:
  sample_rate: 16000

  train_ds:
    manifest_filepath: "src/data/manifests/train_manifest.jsonl"
    sample_rate: 16000
    batch_size: 8  # Reduce dacă ai Out of Memory
    shuffle: true
    num_workers: 4
    pin_memory: true

  validation_ds:
    manifest_filepath: "src/data/manifests/val_manifest.jsonl"
    sample_rate: 16000
    batch_size: 8
    shuffle: false
    num_workers: 4
    pin_memory: true

  test_ds:
    manifest_filepath: "src/data/manifests/test_manifest.jsonl"
    sample_rate: 16000
    batch_size: 1
    shuffle: false
    num_workers: 1

  optim:
    name: adamw
    lr: 0.0001
    betas: [0.9, 0.999]
    weight_decay: 0.0001
    sched:
      name: CosineAnnealing
      warmup_steps: 100
      min_lr: 0.00001

trainer:
  devices: 1  # Număr GPU-uri
  max_epochs: 20
  val_check_interval: 1.0
  accelerator: gpu
  strategy: ddp
  gradient_clip_val: 1.0
  accumulate_grad_batches: 1

  logger: true
  log_every_n_steps: 10

  checkpoint_callback: true
  checkpoint_dir: "checkpoints/"
```

### Pas 2: Script de Fine-Tuning

**Fișier**: `src/models/train.py`

```python
import pytorch_lightning as pl
from omegaconf import OmegaConf
import nemo.collections.asr as nemo_asr

def fine_tune_model():
    # Încarcă model pre-antrenat
    model = nemo_asr.models.EncDecCTCModel.from_pretrained(
        "stt_multilingual_fastconformer_hybrid_large_pc"
    )

    # Actualizează configurația cu datele tale
    model.cfg.train_ds.manifest_filepath = "src/data/manifests/train_manifest.jsonl"
    model.cfg.validation_ds.manifest_filepath = "src/data/manifests/val_manifest.jsonl"

    # Configurează batch size (reduce dacă ai OOM)
    model.cfg.train_ds.batch_size = 8
    model.cfg.validation_ds.batch_size = 8

    # Setup dataloaders
    model.setup_training_data(model.cfg.train_ds)
    model.setup_validation_data(model.cfg.validation_ds)

    # Configurează trainer
    trainer = pl.Trainer(
        devices=1,
        accelerator='gpu',
        max_epochs=20,
        val_check_interval=1.0,
        enable_checkpointing=True,
        logger=True,
        log_every_n_steps=10,
        gradient_clip_val=1.0
    )

    # Antrenează
    trainer.fit(model)

    # Salvează modelul final
    model.save_to("models/romanian_asr_finetuned.nemo")
    print("✅ Model salvat în: models/romanian_asr_finetuned.nemo")

if __name__ == "__main__":
    fine_tune_model()
```

**Rulare**:
```bash
python src/models/train.py
```

**Așteptări**:
- Pentru 194 segmente (< 1 oră), antrenarea va dura ~30-60 minute pe GPU mid-range
- Vei vedea progres bar și loss-ul care scade
- Checkpoint-urile se salvează automat

### Pas 3: Evaluare Model

**Fișier**: `src/models/evaluate.py`

```python
import json
import nemo.collections.asr as nemo_asr
from jiwer import wer, cer

def evaluate_model(model_path, manifest_path):
    # Încarcă model
    model = nemo_asr.models.EncDecCTCModel.restore_from(model_path)
    model.eval()

    # Citește ground truth
    ground_truths = []
    audio_files = []

    with open(manifest_path, 'r', encoding='utf-8') as f:
        for line in f:
            data = json.loads(line)
            audio_files.append(data['audio_filepath'])
            ground_truths.append(data['text'])

    # Generează predicții
    predictions = model.transcribe(audio_files, batch_size=8)

    # Calculează WER și CER
    wer_score = wer(ground_truths, predictions) * 100
    cer_score = cer(ground_truths, predictions) * 100

    print(f"\n📊 Rezultate Evaluare:")
    print(f"   WER (Word Error Rate): {wer_score:.2f}%")
    print(f"   CER (Character Error Rate): {cer_score:.2f}%")

    # Salvează predicții pentru inspecție
    with open('results/predictions.json', 'w', encoding='utf-8') as f:
        results = []
        for audio, gt, pred in zip(audio_files, ground_truths, predictions):
            results.append({
                'audio': audio,
                'ground_truth': gt,
                'prediction': pred
            })
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Predicții salvate în: results/predictions.json")

    return wer_score, cer_score, predictions

if __name__ == "__main__":
    # Evaluează pe test set
    evaluate_model(
        model_path="models/romanian_asr_finetuned.nemo",
        manifest_path="src/data/manifests/test_manifest.jsonl"
    )
```

**Rulare**:
```bash
mkdir results
python src/models/evaluate.py
```

### Pas 4: Analiză Erori

**Fișier**: `src/models/analyze_errors.py`

```python
import json
from jiwer import wer
import pandas as pd

def analyze_errors(predictions_path):
    # Încarcă predicții
    with open(predictions_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Calculează WER per segment
    errors = []
    for item in data:
        gt = item['ground_truth']
        pred = item['prediction']
        segment_wer = wer(gt, pred) * 100

        errors.append({
            'audio': item['audio'],
            'wer': segment_wer,
            'ground_truth': gt,
            'prediction': pred,
            'length': len(gt.split())
        })

    # Sortează după WER
    errors_sorted = sorted(errors, key=lambda x: x['wer'], reverse=True)

    # Top 10 cele mai problematice
    print("\n❌ Top 10 cele mai problematice segmente:")
    for i, err in enumerate(errors_sorted[:10], 1):
        print(f"\n{i}. {err['audio']} (WER: {err['wer']:.1f}%)")
        print(f"   GT:   {err['ground_truth'][:80]}")
        print(f"   PRED: {err['prediction'][:80]}")

    # Salvează ca CSV pentru analiză detaliată
    df = pd.DataFrame(errors_sorted)
    df.to_csv('results/error_analysis.csv', index=False, encoding='utf-8')
    print(f"\n✅ Analiză salvată în: results/error_analysis.csv")

if __name__ == "__main__":
    analyze_errors('results/predictions.json')
```

---

## 📊 Metrici de Evaluare

### WER (Word Error Rate)
- **Ce măsoară**: Procentul de cuvinte greșite
- **Formulă**: WER = (S + D + I) / N × 100%
  - S = Substituiri (cuvinte înlocuite greșit)
  - D = Deletion (cuvinte omise)
  - I = Insertion (cuvinte adăugate în plus)
  - N = Total cuvinte în ground truth
- **Interpretare**:
  - WER < 10% = Excelent
  - WER 10-20% = Bun
  - WER 20-30% = Acceptabil
  - WER > 30% = Slab

### CER (Character Error Rate)
- Similar cu WER dar la nivel de caractere
- Util pentru limbi cu diacritice (ă, â, î, ș, ț)

### Exemple Rezultate Așteptate

Pentru acest proiect (dataset mic, 2 vorbitori):

**Baseline (Whisper large-v3, fără fine-tuning)**:
- WER: 5-15% (Whisper e foarte bun out-of-the-box)

**După fine-tuning pe NeMo**:
- WER: 15-30% (dataset mic, risc de overfit)
- Obiectiv: Îmbunătățire pe testul tău specific

---

## 🎯 Variantă Simplificată: Doar Testare (fără antrenare)

Dacă nu ai timp/GPU pentru fine-tuning, poți face doar evaluare:

**Fișier**: `src/models/test_only.py`

```python
from faster_whisper import WhisperModel
import json
from jiwer import wer, cer

def test_whisper_baseline(manifest_path):
    # Încarcă Whisper
    model = WhisperModel("large-v3", device="cuda", compute_type="float16")

    ground_truths = []
    predictions = []

    with open(manifest_path, 'r', encoding='utf-8') as f:
        for line in f:
            data = json.loads(line)
            audio_path = data['audio_filepath']
            gt_text = data['text']

            # Transcribe
            segments, info = model.transcribe(audio_path, beam_size=5, language="ro")
            pred_text = " ".join([s.text for s in segments]).strip()

            ground_truths.append(gt_text)
            predictions.append(pred_text)

            print(f"✅ Procesat: {audio_path}")

    # Calculează metrici
    wer_score = wer(ground_truths, predictions) * 100
    cer_score = cer(ground_truths, predictions) * 100

    print(f"\n📊 Rezultate Whisper Baseline:")
    print(f"   WER: {wer_score:.2f}%")
    print(f"   CER: {cer_score:.2f}%")

    return wer_score, cer_score

# Test pe test set
test_whisper_baseline("src/data/manifests/test_manifest.jsonl")
```

---

## 📝 Raport Final - Persoana 3

Creează `results/RAPORT_MODEL.md`:

```markdown
# 🤖 Raport Model ML - Persoana 3

## 1. Model Selectat
- **Nume**: [ex: NVIDIA NeMo Conformer]
- **Versiune**: [ex: stt_multilingual_fastconformer_hybrid_large_pc]
- **Motivare alegere**: [de ce ai ales acest model]

## 2. Configurare Hardware
- **GPU**: [ex: NVIDIA RTX 3060, 12GB VRAM]
- **RAM**: [ex: 16GB]
- **CUDA Version**: [ex: 12.1]

## 3. Parametri Antrenare (dacă ai făcut fine-tuning)
- **Batch Size**: 8
- **Learning Rate**: 0.0001
- **Epoci**: 20
- **Optimizer**: AdamW
- **Timp total antrenare**: [ex: 45 minute]

## 4. Rezultate

### 4.1. Metrici pe Test Set
| Metrică | Baseline (pre-trained) | După Fine-Tuning |
|---------|------------------------|------------------|
| WER     | [X.X]%                | [Y.Y]%           |
| CER     | [X.X]%                | [Y.Y]%           |

### 4.2. Analiză Erori
**Tipuri de erori comune**:
1. [ex: Diacritice greșite (a vs ă)]
2. [ex: Regionalisme nerecunoscute]
3. [ex: Cifre transcrise greșit]

**Cele mai problematice segmente**:
- `v1_seg_XXX`: WER XX% (motiv: [zgomot/regionalisme/etc])
- ...

## 5. Concluzii
- [Analiza ta despre performanța modelului]
- [Ce se poate îmbunătăți]
- [Limitări identificate]

## 6. Fișiere Generate
- ✅ `models/romanian_asr_finetuned.nemo` - Model final
- ✅ `results/predictions.json` - Predicții complete
- ✅ `results/error_analysis.csv` - Analiză detaliată erori
- ✅ `checkpoints/` - Checkpoint-uri intermediare
```

---

## ✅ Checklist Final Persoana 3

- [ ] Am verificat că am GPU funcțional (sau am plan alternativ)
- [ ] Am instalat toate dependințele (PyTorch, NeMo, etc.)
- [ ] Am ales un model ASR (RobinASR sau NeMo)
- [ ] Am rulat testare baseline (pre-trained model)
- [ ] Am făcut fine-tuning (dacă este posibil) sau doar evaluare
- [ ] Am calculat WER și CER pe test set
- [ ] Am analizat erorile și am identificat pattern-uri
- [ ] Am documentat tot procesul în `RAPORT_MODEL.md`
- [ ] Am salvat modelul final și rezultatele
- [ ] Am pregătit date pentru Persoana 4 (raport final)

---

## 🆘 Troubleshooting

### Eroare: CUDA Out of Memory
```python
# Reduce batch_size în config
model.cfg.train_ds.batch_size = 4  # sau 2
model.cfg.validation_ds.batch_size = 4
```

### Eroare: NeMo not found
```bash
pip install --upgrade nemo_toolkit[asr]
```

### Model prea mare pentru RAM
```python
# Folosește un model mai mic
model = nemo_asr.models.EncDecCTCModel.from_pretrained(
    "stt_en_conformer_ctc_small"  # ~140MB vs ~1GB
)
```

### Antrenarea e prea lentă
- Folosește Google Colab cu GPU gratuit
- Sau rulează doar evaluare pe model pre-antrenat

---

## 📚 Resurse Utile

- [NVIDIA NeMo Documentation](https://docs.nvidia.com/deeplearning/nemo/user-guide/docs/en/stable/asr/intro.html)
- [RobinASR GitHub](https://github.com/racai-ai/RobinASR)
- [WER Calculation](https://github.com/jitsi/jiwer)
- [PyTorch Lightning](https://lightning.ai/docs/pytorch/stable/)

---

**Succes cu antrenarea! Remember: Un WER de 20-30% pe un dataset mic e normal. Importante sunt învățăturile despre proces!**
