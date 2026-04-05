#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script pentru testarea baseline cu Whisper - Persoana 3
Evaluează Whisper large-v3 fără fine-tuning pe test set
"""
import json
import os
import sys
import time
from faster_whisper import WhisperModel
from jiwer import wer, cer

# Fix encoding pentru Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Găsește rădăcina proiectului
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))  # Urcă 2 niveluri

# Configurare cu căi absolute
TEST_MANIFEST = os.path.join(PROJECT_ROOT, "src", "data", "manifests", "test_manifest.jsonl")
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "results", "predictions_baseline_whisper.json")
MODEL_SIZE = "large-v3"
DEVICE = "cpu"  # CPU pentru compatibilitate
COMPUTE_TYPE = "int8"  # int8 pentru CPU


def load_test_data(manifest_path):
    """Încarcă datele de test din manifest"""
    test_data = []

    if not os.path.exists(manifest_path):
        raise FileNotFoundError(f"Manifestul {manifest_path} nu există!")

    with open(manifest_path, 'r', encoding='utf-8') as f:
        for line in f:
            test_data.append(json.loads(line))

    return test_data


def transcribe_with_whisper(model, audio_files):
    """Transcrie fișierele audio cu Whisper"""
    predictions = []
    total_time = 0

    print(f"\n🎙️  Transcriere {len(audio_files)} fișiere...\n")

    for i, audio_path in enumerate(audio_files, 1):
        # Construiește calea absolută dacă e relativă
        if not os.path.isabs(audio_path):
            audio_path_abs = os.path.join(PROJECT_ROOT, audio_path)
        else:
            audio_path_abs = audio_path

        if not os.path.exists(audio_path_abs):
            print(f"⚠️  Fișier lipsă: {audio_path_abs}")
            predictions.append("")
            continue

        start_time = time.time()

        # Transcriere (folosește calea absolută)
        segments, info = model.transcribe(
            audio_path_abs,
            beam_size=5,
            language="ro"
        )

        # Extrage textul
        text = " ".join([s.text for s in segments]).strip()
        predictions.append(text)

        elapsed = time.time() - start_time
        total_time += elapsed

        print(f"[{i}/{len(audio_files)}] {audio_path}")
        print(f"   Timp: {elapsed:.2f}s | Text: {text[:60]}...")

    avg_time = total_time / len(audio_files) if audio_files else 0
    print(f"\n⏱️  Timp total: {total_time:.2f}s")
    print(f"   Timp mediu/segment: {avg_time:.2f}s\n")

    return predictions, avg_time


def calculate_metrics(ground_truths, predictions):
    """Calculează WER și CER"""
    wer_score = wer(ground_truths, predictions) * 100
    cer_score = cer(ground_truths, predictions) * 100

    return wer_score, cer_score


def save_results(test_data, predictions, wer_score, cer_score, avg_time, output_file):
    """Salvează rezultatele în format JSON"""
    results = {
        'model': MODEL_SIZE,
        'device': DEVICE,
        'compute_type': COMPUTE_TYPE,
        'metrics': {
            'wer': round(wer_score, 2),
            'cer': round(cer_score, 2),
            'avg_inference_time_per_segment': round(avg_time, 2)
        },
        'predictions': []
    }

    for data, pred in zip(test_data, predictions):
        results['predictions'].append({
            'audio': data['audio_filepath'],
            'duration': data['duration'],
            'ground_truth': data['text'],
            'prediction': pred
        })

    # Asigură-te că directorul există
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"✅ Rezultate salvate în: {output_file}")


def print_summary(wer_score, cer_score, total_segments):
    """Afișează sumar rezultate"""
    print("\n" + "="*80)
    print("📊 REZULTATE BASELINE - WHISPER LARGE-V3")
    print("="*80)
    print(f"\n📈 Metrici:")
    print(f"   WER (Word Error Rate):       {wer_score:.2f}%")
    print(f"   CER (Character Error Rate):  {cer_score:.2f}%")
    print(f"   Total segmente evaluate:     {total_segments}")

    print(f"\n📊 Interpretare:")
    if wer_score < 10:
        print(f"   ✅ Excelent! WER < 10%")
    elif wer_score < 20:
        print(f"   ✅ Bun! WER între 10-20%")
    elif wer_score < 30:
        print(f"   ⚠️  Acceptabil. WER între 20-30%")
    else:
        print(f"   ❌ Slab. WER > 30%")

    print(f"\n💡 Observații:")
    print(f"   - Acesta este baseline-ul (model pre-antrenat, fără fine-tuning)")
    print(f"   - WER-ul real poate fi mai bun dacă transcrierile din manifest au erori")
    print(f"   - Folosește aceste rezultate pentru comparație cu fine-tuning")
    print("\n" + "="*80 + "\n")


def main():
    print("="*80)
    print("🚀 TESTARE BASELINE - WHISPER LARGE-V3")
    print("="*80)

    # 1. Încarcă date test
    print(f"\n📂 Încărcare date de test din: {TEST_MANIFEST}")
    test_data = load_test_data(TEST_MANIFEST)
    print(f"   Total segmente: {len(test_data)}")

    # 2. Încarcă model Whisper
    print(f"\n🤖 Încărcare model: {MODEL_SIZE}")
    print(f"   Device: {DEVICE}")
    print(f"   Compute type: {COMPUTE_TYPE}")

    try:
        model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)
        print(f"   ✅ Model încărcat cu succes")
    except Exception as e:
        print(f"   ❌ Eroare la încărcare model: {e}")
        print(f"\n💡 Soluții:")
        print(f"   1. Verifică că ai instalat faster-whisper: pip install faster-whisper")
        print(f"   2. Dacă nu ai GPU, modifică DEVICE='cpu' în script")
        print(f"   3. Pentru VRAM limitat, folosește MODEL_SIZE='medium' sau 'base'")
        return

    # 3. Extrage ground truth și căi audio
    ground_truths = [item['text'] for item in test_data]
    audio_files = [item['audio_filepath'] for item in test_data]

    # 4. Transcriere
    predictions, avg_time = transcribe_with_whisper(model, audio_files)

    # 5. Calculează metrici
    print("📊 Calculare WER și CER...")
    wer_score, cer_score = calculate_metrics(ground_truths, predictions)

    # 6. Afișează rezultate
    print_summary(wer_score, cer_score, len(test_data))

    # 7. Salvează rezultate
    save_results(test_data, predictions, wer_score, cer_score, avg_time, OUTPUT_FILE)

    # 8. Următorii pași
    print("📝 Următorii pași:")
    print(f"   1. Verifică rezultatele în: {OUTPUT_FILE}")
    print(f"   2. Rulează analiză erori: python src/models/analyze_errors.py")
    print(f"   3. (Opțional) Încearcă fine-tuning: python src/models/train_nemo.py")
    print(f"   4. Documentează rezultatele în: results/RAPORT_MODEL.md\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Proces întrerupt de utilizator.")
    except Exception as e:
        print(f"\n❌ Eroare: {e}")
        import traceback
        traceback.print_exc()
