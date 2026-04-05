#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script pentru testarea RobinASR API - Persoana 3
RobinASR este un model ASR specific pentru limba română dezvoltat de RACAI

API: https://relate.racai.ro/index.php?path=robin/asr
Documentație: https://github.com/racai-ai/RobinASR
"""
import json
import os
import sys
import requests
import time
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
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "results", "predictions_robin_asr.json")
ROBIN_API_URL = "https://relate.racai.ro/index.php?path=robin/asr"


def load_test_data(manifest_path):
    """Încarcă datele de test din manifest"""
    test_data = []

    if not os.path.exists(manifest_path):
        raise FileNotFoundError(f"Manifestul {manifest_path} nu există!")

    with open(manifest_path, 'r', encoding='utf-8') as f:
        for line in f:
            test_data.append(json.loads(line))

    return test_data


def transcribe_with_robin_asr(audio_path):
    """
    Transcrie un fișier audio folosind RobinASR API

    Args:
        audio_path: Calea către fișierul audio WAV (relativă sau absolută)

    Returns:
        text: Transcrierea (string) sau None dacă eroare
    """
    # Construiește calea absolută dacă e relativă
    if not os.path.isabs(audio_path):
        audio_path_abs = os.path.join(PROJECT_ROOT, audio_path)
    else:
        audio_path_abs = audio_path

    if not os.path.exists(audio_path_abs):
        print(f"⚠️  Fișier lipsă: {audio_path_abs}")
        return None

    try:
        # Deschide fișierul audio (folosește calea absolută)
        with open(audio_path_abs, 'rb') as audio_file:
            files = {'file': audio_file}

            # Trimite request la API
            response = requests.post(ROBIN_API_URL, files=files, timeout=60)

        # Verifică răspuns
        if response.status_code == 200:
            # Încearcă să parseze JSON
            try:
                result = response.json()

                # Extrage textul din răspuns
                # Structura răspunsului poate varia, adaptează după nevoie
                if isinstance(result, dict):
                    text = result.get('text', result.get('transcript', result.get('transcription', '')))
                elif isinstance(result, list) and len(result) > 0:
                    text = result[0].get('text', '')
                else:
                    text = str(result)

                return text.strip()
            except ValueError as json_err:
                # Răspunsul nu e JSON valid
                print(f"⚠️  API a returnat răspuns non-JSON: {response.text[:100]}")
                return None
        else:
            print(f"⚠️  Eroare API: Status {response.status_code}")
            print(f"   Răspuns: {response.text[:200]}")
            return None

    except requests.exceptions.Timeout:
        print(f"⚠️  Timeout la API pentru {audio_path}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"⚠️  Eroare request: {e}")
        return None
    except Exception as e:
        print(f"⚠️  Eroare neașteptată: {e}")
        return None


def test_robin_asr(test_data):
    """Testează RobinASR pe toate segmentele"""
    predictions = []
    total_time = 0
    failed_count = 0

    print(f"\n🎙️  Transcriere {len(test_data)} fișiere cu RobinASR API...\n")
    print("⚠️  ATENȚIE: API-ul poate fi lent sau poate avea rate limiting!")
    print("   Fiecare request poate dura 5-30 secunde.\n")

    for i, item in enumerate(test_data, 1):
        audio_path = item['audio_filepath']

        print(f"[{i}/{len(test_data)}] Procesare: {audio_path}")

        start_time = time.time()

        # Transcrie
        prediction = transcribe_with_robin_asr(audio_path)

        elapsed = time.time() - start_time
        total_time += elapsed

        if prediction is None:
            prediction = ""
            failed_count += 1
            print(f"   ❌ Eșuat (Timp: {elapsed:.2f}s)")
        else:
            print(f"   ✅ Succes (Timp: {elapsed:.2f}s)")
            print(f"   Text: {prediction[:60]}...")

        predictions.append(prediction)

        # Pauză între request-uri pentru a nu suprasolicita API-ul
        if i < len(test_data):
            time.sleep(1)  # 1 secundă pauză

    avg_time = total_time / len(test_data) if test_data else 0

    print(f"\n⏱️  Timp total: {total_time:.2f}s")
    print(f"   Timp mediu/segment: {avg_time:.2f}s")

    if failed_count > 0:
        print(f"\n⚠️  Atenție: {failed_count}/{len(test_data)} segmente au eșuat!")
        print("   Posibile cauze:")
        print("   - API-ul este indisponibil")
        print("   - Rate limiting (prea multe request-uri)")
        print("   - Probleme de conexiune internet")
        print("   - Format audio incompatibil")

    return predictions, avg_time, failed_count


def calculate_metrics(ground_truths, predictions):
    """Calculează WER și CER, ignorând predicțiile eșuate"""
    # Filtrează perechile unde predicția e validă
    valid_pairs = [(gt, pred) for gt, pred in zip(ground_truths, predictions) if pred]

    if not valid_pairs:
        print("❌ Nu există predicții valide pentru a calcula metrici!")
        return None, None

    valid_gt, valid_pred = zip(*valid_pairs)

    wer_score = wer(valid_gt, valid_pred) * 100
    cer_score = cer(valid_gt, valid_pred) * 100

    return wer_score, cer_score


def save_results(test_data, predictions, wer_score, cer_score, avg_time, failed_count, output_file):
    """Salvează rezultatele în format JSON"""
    results = {
        'model': 'RobinASR',
        'api_url': ROBIN_API_URL,
        'metrics': {
            'wer': round(wer_score, 2) if wer_score is not None else None,
            'cer': round(cer_score, 2) if cer_score is not None else None,
            'avg_inference_time_per_segment': round(avg_time, 2),
            'total_segments': len(test_data),
            'failed_segments': failed_count,
            'success_rate': round((len(test_data) - failed_count) / len(test_data) * 100, 1)
        },
        'predictions': []
    }

    for data, pred in zip(test_data, predictions):
        results['predictions'].append({
            'audio': data['audio_filepath'],
            'duration': data['duration'],
            'ground_truth': data['text'],
            'prediction': pred if pred else "[FAILED]"
        })

    # Asigură-te că directorul există
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"✅ Rezultate salvate în: {output_file}")


def print_summary(wer_score, cer_score, total_segments, failed_count):
    """Afișează sumar rezultate"""
    print("\n" + "="*80)
    print("📊 REZULTATE ROBIN ASR")
    print("="*80)

    success_rate = (total_segments - failed_count) / total_segments * 100

    print(f"\n📈 Statistici:")
    print(f"   Total segmente testate:      {total_segments}")
    print(f"   Segmente transcrise cu succes: {total_segments - failed_count}")
    print(f"   Segmente eșuate:             {failed_count}")
    print(f"   Rata de succes:              {success_rate:.1f}%")

    if wer_score is not None:
        print(f"\n📊 Metrici (pe segmentele valide):")
        print(f"   WER (Word Error Rate):       {wer_score:.2f}%")
        print(f"   CER (Character Error Rate):  {cer_score:.2f}%")

        print(f"\n📊 Interpretare:")
        if wer_score < 10:
            print(f"   ✅ Excelent! WER < 10%")
        elif wer_score < 20:
            print(f"   ✅ Bun! WER între 10-20%")
        elif wer_score < 30:
            print(f"   ⚠️  Acceptabil. WER între 20-30%")
        else:
            print(f"   ❌ Slab. WER > 30%")
    else:
        print(f"\n⚠️  Nu s-au putut calcula metrici (toate segmentele au eșuat)")

    print(f"\n💡 Observații:")
    print(f"   - RobinASR este dezvoltat specific pentru limba română")
    print(f"   - API-ul poate fi lent sau instabil (serviciu public gratuit)")
    print(f"   - Pentru comparație, rulează și test_baseline_whisper.py")
    print("\n" + "="*80 + "\n")


def main():
    print("="*80)
    print("🚀 TESTARE ROBIN ASR - Model Românesc RACAI")
    print("="*80)

    print("""
📝 Despre RobinASR:
   - Dezvoltat de RACAI (Institutul de Cercetări pentru Inteligență Artificială)
   - Specializat pentru limba română
   - API gratuit disponibil public

⚠️  Limitări API:
   - Poate fi lent (5-30s per segment)
   - Poate avea rate limiting
   - Necesită conexiune internet stabilă
   - Nu este garantată disponibilitatea 24/7
    """)

    # 1. Încarcă date test
    print(f"\n📂 Încărcare date de test din: {TEST_MANIFEST}")
    test_data = load_test_data(TEST_MANIFEST)
    print(f"   Total segmente: {len(test_data)}")

    # 2. Întreabă confirmarea utilizatorului
    print(f"\n⏱️  Timp estimat: {len(test_data) * 15} secunde (~{len(test_data) * 15 / 60:.1f} minute)")
    response = input("\nContinuăm cu testarea? (da/nu): ").strip().lower()

    if response != 'da':
        print("\nTestare anulată de utilizator.")
        return

    # 3. Extrage ground truth
    ground_truths = [item['text'] for item in test_data]

    # 4. Transcriere cu RobinASR
    predictions, avg_time, failed_count = test_robin_asr(test_data)

    # 5. Calculează metrici
    print("\n📊 Calculare WER și CER...")
    wer_score, cer_score = calculate_metrics(ground_truths, predictions)

    # 6. Afișează rezultate
    print_summary(wer_score, cer_score, len(test_data), failed_count)

    # 7. Salvează rezultate
    save_results(test_data, predictions, wer_score, cer_score, avg_time, failed_count, OUTPUT_FILE)

    # 8. Următorii pași
    print("📝 Următorii pași:")
    print(f"   1. Verifică rezultatele în: {OUTPUT_FILE}")
    print(f"   2. Compară cu Whisper: python src/models/test_baseline_whisper.py")
    print(f"   3. Rulează analiză erori: python src/models/analyze_errors.py")
    print(f"   4. Documentează în: results/RAPORT_MODEL.md")
    print(f"\n💡 Pentru comparație completă, testează ambele modele:")
    print(f"   - RobinASR (specific română)")
    print(f"   - Whisper large-v3 (multilingv, mai robust)\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Proces întrerupt de utilizator.")
    except Exception as e:
        print(f"\n❌ Eroare: {e}")
        import traceback
        traceback.print_exc()
