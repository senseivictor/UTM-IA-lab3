#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script pentru fine-tuning cu NVIDIA NeMo - Persoana 3
OPȚIONAL: Doar dacă ai GPU și vrei să încerci fine-tuning
ATENȚIE: Acest script necesită GPU NVIDIA cu CUDA
"""
import os
import sys

# Fix encoding pentru Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                    FINE-TUNING CU NVIDIA NeMo                              ║
╚════════════════════════════════════════════════════════════════════════════╝

⚠️  ATENȚIE: Acest script necesită:
   1. GPU NVIDIA cu CUDA (minim 8GB VRAM)
   2. PyTorch cu CUDA support
   3. NVIDIA NeMo instalat

💡 Dacă NU ai GPU sau întâmpini probleme, SĂRI PESTE acest pas!
   Baseline-ul Whisper (test_baseline_whisper.py) este suficient pentru proiect.

📝 Instalare dependințe:
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
   pip install nemo_toolkit[asr]

🚀 Verifică GPU:
   nvidia-smi

Continuă? (apasă Ctrl+C pentru a anula)
""")

try:
    import torch
    import pytorch_lightning as pl
    import nemo.collections.asr as nemo_asr
    from omegaconf import OmegaConf
except ImportError as e:
    print(f"\n❌ Eroare import: {e}")
    print("\n💡 Instalează dependințele:")
    print("   pip install torch pytorch-lightning")
    print("   pip install nemo_toolkit[asr]")
    print("   pip install omegaconf")
    exit(1)

# Verificare GPU
if not torch.cuda.is_available():
    print("\n⚠️  GPU CUDA nu este disponibil!")
    print("\n💡 Opțiuni:")
    print("   1. Folosește Google Colab (gratuit cu GPU T4)")
    print("   2. Rulează doar baseline Whisper (suficient pentru proiect)")
    print("   3. Modifică script pentru CPU (FOARTE LENT, nu recomandat)")
    response = input("\nContinui pe CPU? (da/nu): ")
    if response.lower() != 'da':
        print("Proces anulat.")
        exit(0)
    DEVICE = "cpu"
else:
    DEVICE = "cuda"
    print(f"\n✅ GPU detectat: {torch.cuda.get_device_name(0)}")
    print(f"   VRAM disponibil: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")

# Configurare
TRAIN_MANIFEST = "src/data/manifests/train_manifest.jsonl"
VAL_MANIFEST = "src/data/manifests/val_manifest.jsonl"
TEST_MANIFEST = "src/data/manifests/test_manifest.jsonl"
OUTPUT_MODEL_PATH = "models/romanian_asr_finetuned.nemo"
CHECKPOINT_DIR = "checkpoints/"

# Hyperparametri (CONSERVATIVI pentru dataset mic!)
BATCH_SIZE = 4  # Mic pentru a evita overfitting
LEARNING_RATE = 0.00001  # Foarte mic pentru fine-tuning
MAX_EPOCHS = 10  # Puține epoci (dataset mic)
GRADIENT_CLIP_VAL = 1.0


def verify_manifests():
    """Verifică că manifestele există"""
    for manifest in [TRAIN_MANIFEST, VAL_MANIFEST, TEST_MANIFEST]:
        if not os.path.exists(manifest):
            raise FileNotFoundError(f"Manifest lipsă: {manifest}")
    print("✅ Toate manifestele există")


def fine_tune_model():
    """Fine-tuning model ASR cu NeMo"""

    print("\n" + "="*80)
    print("🚀 FINE-TUNING MODEL ASR CU NeMo")
    print("="*80)

    # 1. Verifică manifeste
    print("\n📂 Verificare manifeste...")
    verify_manifests()

    # 2. Încarcă model pre-antrenat
    print("\n🤖 Încărcare model pre-antrenat...")
    print("   ATENȚIE: Prima rulare va descărca ~1GB de date!")

    try:
        # Folosim un model multilingual care suportă română
        model_name = "stt_multilingual_fastconformer_hybrid_large_pc"
        print(f"   Model: {model_name}")

        model = nemo_asr.models.EncDecCTCModel.from_pretrained(model_name)
        print("   ✅ Model încărcat cu succes")

    except Exception as e:
        print(f"   ❌ Eroare la încărcare: {e}")
        print("\n💡 Alternative:")
        print("   1. Încearcă un model mai mic:")
        print("      model_name = 'stt_en_conformer_ctc_small'")
        print("   2. Verifică conexiunea la internet")
        print("   3. Folosește doar baseline Whisper (suficient!)")
        return

    # 3. Configurare dataset
    print("\n📊 Configurare dataset...")

    # Actualizează configurația modelului
    model.cfg.train_ds.manifest_filepath = TRAIN_MANIFEST
    model.cfg.validation_ds.manifest_filepath = VAL_MANIFEST

    # Setări conservatoare pentru dataset mic
    model.cfg.train_ds.batch_size = BATCH_SIZE
    model.cfg.train_ds.shuffle = True
    model.cfg.train_ds.num_workers = 2

    model.cfg.validation_ds.batch_size = BATCH_SIZE
    model.cfg.validation_ds.shuffle = False
    model.cfg.validation_ds.num_workers = 2

    # Setup dataloaders
    try:
        model.setup_training_data(model.cfg.train_ds)
        model.setup_validation_data(model.cfg.validation_ds)
        print("   ✅ Dataloaders configurați")
    except Exception as e:
        print(f"   ❌ Eroare la setup dataloaders: {e}")
        print("\n💡 Verifică că:")
        print("   1. Toate fișierele audio din manifeste există")
        print("   2. Formatul manifestelor este corect (JSONL)")
        return

    # 4. Configurare optimizer
    print("\n⚙️  Configurare optimizer...")
    model.cfg.optim.name = 'adamw'
    model.cfg.optim.lr = LEARNING_RATE
    model.cfg.optim.betas = [0.9, 0.999]
    model.cfg.optim.weight_decay = 0.0001

    print(f"   Learning rate: {LEARNING_RATE}")
    print(f"   Optimizer: AdamW")

    # 5. Configurare trainer
    print("\n🏋️  Configurare trainer PyTorch Lightning...")

    os.makedirs(CHECKPOINT_DIR, exist_ok=True)

    trainer = pl.Trainer(
        devices=1,
        accelerator='gpu' if DEVICE == 'cuda' else 'cpu',
        max_epochs=MAX_EPOCHS,
        val_check_interval=1.0,  # Validare după fiecare epocă
        enable_checkpointing=True,
        default_root_dir=CHECKPOINT_DIR,
        log_every_n_steps=5,
        gradient_clip_val=GRADIENT_CLIP_VAL,
        accumulate_grad_batches=1,
        enable_progress_bar=True,
        enable_model_summary=True
    )

    print(f"   Max epochs: {MAX_EPOCHS}")
    print(f"   Gradient clip: {GRADIENT_CLIP_VAL}")
    print(f"   Checkpoint dir: {CHECKPOINT_DIR}")

    # 6. Antrenare
    print("\n" + "="*80)
    print("🚀 ÎNCEPE ANTRENAREA")
    print("="*80)
    print("\n💡 Observații:")
    print("   - Procesul poate dura 30-60 minute (depinde de GPU)")
    print("   - Urmărește loss-ul - ar trebui să scadă")
    print("   - Pe dataset mic, risc de overfitting după câteva epoci")
    print("   - Poți opri cu Ctrl+C oricând (ultimul checkpoint se va salva)")
    print("\n")

    try:
        trainer.fit(model)
        print("\n✅ Antrenare finalizată cu succes!")

    except KeyboardInterrupt:
        print("\n\n⚠️  Antrenare întreruptă de utilizator.")
        print("   Ultimul checkpoint a fost salvat automat.")

    except Exception as e:
        print(f"\n❌ Eroare în timpul antrenării: {e}")
        print("\n💡 Posibile cauze:")
        print("   - Out of Memory (OOM): Reduce BATCH_SIZE la 2 sau 1")
        print("   - Fișiere audio corupte: Verifică manifestele")
        print("   - CUDA error: Restart Python kernel")
        import traceback
        traceback.print_exc()
        return

    # 7. Salvare model final
    print(f"\n💾 Salvare model final în: {OUTPUT_MODEL_PATH}")

    try:
        os.makedirs(os.path.dirname(OUTPUT_MODEL_PATH), exist_ok=True)
        model.save_to(OUTPUT_MODEL_PATH)
        print(f"   ✅ Model salvat: {OUTPUT_MODEL_PATH}")

    except Exception as e:
        print(f"   ❌ Eroare la salvare: {e}")

    # 8. Următorii pași
    print("\n" + "="*80)
    print("✅ FINE-TUNING COMPLETAT")
    print("="*80)
    print("\n📝 Următorii pași:")
    print(f"   1. Evaluează modelul: python src/models/evaluate_nemo.py")
    print(f"   2. Compară cu baseline Whisper")
    print(f"   3. Documentează în: results/RAPORT_MODEL.md")
    print("\n💡 Fișiere generate:")
    print(f"   - Model: {OUTPUT_MODEL_PATH}")
    print(f"   - Checkpoints: {CHECKPOINT_DIR}")
    print("\n")


if __name__ == "__main__":
    try:
        input("Apasă Enter pentru a continua sau Ctrl+C pentru a anula...")
        fine_tune_model()
    except KeyboardInterrupt:
        print("\n\nProces anulat de utilizator.")
    except Exception as e:
        print(f"\n❌ Eroare: {e}")
        import traceback
        traceback.print_exc()
