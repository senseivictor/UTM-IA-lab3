#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script pentru analiza erorilor modelului ASR - Persoana 3
Analizează predicțiile și identifică pattern-uri de erori
"""
import json
import pandas as pd
from jiwer import wer
import matplotlib.pyplot as plt
import os
import sys

# Fix encoding pentru Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Găsește rădăcina proiectului
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))  # Urcă 2 niveluri

# Configurare cu căi absolute
PREDICTIONS_FILE = os.path.join(PROJECT_ROOT, "results", "predictions_baseline_whisper.json")
OUTPUT_CSV = os.path.join(PROJECT_ROOT, "results", "error_analysis.csv")
OUTPUT_PLOTS = os.path.join(PROJECT_ROOT, "results", "plots")


def load_predictions(predictions_file):
    """Încarcă predicțiile din fișier JSON"""
    if not os.path.exists(predictions_file):
        raise FileNotFoundError(
            f"Fișierul {predictions_file} nu există!\n"
            f"Rulează mai întâi: python src/models/test_baseline_whisper.py"
        )

    with open(predictions_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return data


def calculate_per_segment_errors(predictions_data):
    """Calculează WER per segment"""
    errors = []

    for item in predictions_data['predictions']:
        gt = item['ground_truth']
        pred = item['prediction']

        # Calculează WER pentru acest segment
        segment_wer = wer(gt, pred) * 100

        # Analiză detalii
        gt_words = gt.split()
        pred_words = pred.split()

        errors.append({
            'audio': item['audio'],
            'duration': item['duration'],
            'wer': segment_wer,
            'ground_truth': gt,
            'prediction': pred,
            'gt_length_words': len(gt_words),
            'pred_length_words': len(pred_words),
            'gt_length_chars': len(gt),
            'pred_length_chars': len(pred),
            'source': 'v1' if 'v1' in item['audio'] else 'v2'
        })

    return errors


def categorize_errors(errors_df):
    """Categorize tipuri de erori comune"""
    categories = {
        'perfect': [],        # WER = 0%
        'minor': [],          # WER < 10%
        'moderate': [],       # WER 10-30%
        'severe': []          # WER > 30%
    }

    for idx, row in errors_df.iterrows():
        if row['wer'] == 0:
            categories['perfect'].append(idx)
        elif row['wer'] < 10:
            categories['minor'].append(idx)
        elif row['wer'] <= 30:
            categories['moderate'].append(idx)
        else:
            categories['severe'].append(idx)

    return categories


def identify_error_patterns(errors_df):
    """Identifică pattern-uri comune de erori"""
    patterns = {
        'diacritics': 0,
        'numbers': 0,
        'length_mismatch': 0,
        'empty_prediction': 0
    }

    for idx, row in errors_df.iterrows():
        gt = row['ground_truth']
        pred = row['prediction']

        # Predicție goală
        if not pred.strip():
            patterns['empty_prediction'] += 1
            continue

        # Diferență mare de lungime (posibile omisiuni/adăugări)
        len_diff = abs(row['gt_length_words'] - row['pred_length_words'])
        if len_diff > 3:
            patterns['length_mismatch'] += 1

        # Detectare probleme cu numere (simplist: conține cifre)
        if any(char.isdigit() for char in gt) or any(char.isdigit() for char in pred):
            patterns['numbers'] += 1

        # Detectare diacritice (verifică dacă textele diferă doar la diacritice)
        gt_no_diacritics = remove_diacritics(gt)
        pred_no_diacritics = remove_diacritics(pred)
        if gt_no_diacritics.lower() == pred_no_diacritics.lower() and gt != pred:
            patterns['diacritics'] += 1

    return patterns


def remove_diacritics(text):
    """Elimină diacritice din text"""
    replacements = {
        'ă': 'a', 'â': 'a', 'î': 'i', 'ș': 's', 'ț': 't',
        'Ă': 'A', 'Â': 'A', 'Î': 'I', 'Ș': 'S', 'Ț': 'T'
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def print_analysis(errors_df, categories, patterns, model_info):
    """Afișează analiza detaliată"""
    print("\n" + "="*80)
    print("🔍 ANALIZĂ DETALIATĂ ERORI")
    print("="*80)

    # Info model
    print(f"\n🤖 Model: {model_info.get('model', 'N/A')}")
    print(f"   WER global: {model_info['metrics']['wer']:.2f}%")
    print(f"   CER global: {model_info['metrics']['cer']:.2f}%")

    # Distribuție erori
    print(f"\n📊 Distribuție Severitate Erori:")
    print(f"   ✅ Perfect (WER = 0%):        {len(categories['perfect']):>3} segmente "
          f"({len(categories['perfect'])/len(errors_df)*100:.1f}%)")
    print(f"   ✅ Minore (WER < 10%):        {len(categories['minor']):>3} segmente "
          f"({len(categories['minor'])/len(errors_df)*100:.1f}%)")
    print(f"   ⚠️  Moderate (WER 10-30%):    {len(categories['moderate']):>3} segmente "
          f"({len(categories['moderate'])/len(errors_df)*100:.1f}%)")
    print(f"   ❌ Severe (WER > 30%):        {len(categories['severe']):>3} segmente "
          f"({len(categories['severe'])/len(errors_df)*100:.1f}%)")

    # Statistici
    print(f"\n📈 Statistici WER:")
    print(f"   Medie:    {errors_df['wer'].mean():.2f}%")
    print(f"   Mediană:  {errors_df['wer'].median():.2f}%")
    print(f"   Min:      {errors_df['wer'].min():.2f}%")
    print(f"   Max:      {errors_df['wer'].max():.2f}%")
    print(f"   Std Dev:  {errors_df['wer'].std():.2f}%")

    # Comparație surse
    print(f"\n📚 Performanță pe Surse:")
    for source in ['v1', 'v2']:
        source_df = errors_df[errors_df['source'] == source]
        if len(source_df) > 0:
            print(f"   {source}: WER mediu = {source_df['wer'].mean():.2f}% "
                  f"({len(source_df)} segmente)")

    # Pattern-uri erori
    print(f"\n🔍 Pattern-uri Erori Identificate:")
    print(f"   Diacritice:               {patterns['diacritics']} segmente")
    print(f"   Numere problematice:      {patterns['numbers']} segmente")
    print(f"   Diferențe mari lungime:   {patterns['length_mismatch']} segmente")
    print(f"   Predicții goale:          {patterns['empty_prediction']} segmente")

    # Top 10 cele mai problematice
    print(f"\n❌ Top 10 Cele Mai Problematice Segmente:")
    print("─"*80)
    top_errors = errors_df.nlargest(10, 'wer')

    for i, (idx, row) in enumerate(top_errors.iterrows(), 1):
        print(f"\n{i}. {row['audio']} (WER: {row['wer']:.1f}%)")
        print(f"   GT:   {row['ground_truth'][:70]}")
        print(f"   PRED: {row['prediction'][:70]}")

    print("\n" + "="*80 + "\n")


def create_visualizations(errors_df, output_dir):
    """Creează grafice de analiză"""
    os.makedirs(output_dir, exist_ok=True)

    # 1. Distribuție WER
    plt.figure(figsize=(10, 6))
    plt.hist(errors_df['wer'], bins=20, edgecolor='black', alpha=0.7, color='#3498db')
    plt.axvline(errors_df['wer'].mean(), color='red', linestyle='--',
                linewidth=2, label=f'Medie: {errors_df["wer"].mean():.1f}%')
    plt.xlabel('WER (%)', fontsize=12)
    plt.ylabel('Număr Segmente', fontsize=12)
    plt.title('Distribuție Word Error Rate', fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'wer_distribution.png'), dpi=300)
    plt.close()
    print(f"✅ Grafic salvat: {output_dir}/wer_distribution.png")

    # 2. WER vs Lungime segment
    plt.figure(figsize=(10, 6))
    plt.scatter(errors_df['gt_length_words'], errors_df['wer'],
                alpha=0.6, s=50, color='#e74c3c')
    plt.xlabel('Lungime Text (cuvinte)', fontsize=12)
    plt.ylabel('WER (%)', fontsize=12)
    plt.title('Corelație Lungime vs WER', fontsize=14, fontweight='bold')
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'length_vs_wer.png'), dpi=300)
    plt.close()
    print(f"✅ Grafic salvat: {output_dir}/length_vs_wer.png")

    # 3. Comparație surse
    if 'source' in errors_df.columns:
        plt.figure(figsize=(8, 6))
        source_stats = errors_df.groupby('source')['wer'].mean()
        bars = plt.bar(source_stats.index, source_stats.values,
                       color=['#3498db', '#e67e22'], alpha=0.8, edgecolor='black')
        plt.ylabel('WER Mediu (%)', fontsize=12)
        plt.xlabel('Sursă', fontsize=12)
        plt.title('Performanță pe Surse', fontsize=14, fontweight='bold')
        plt.grid(axis='y', alpha=0.3)

        # Adaugă valori pe bare
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}%', ha='center', va='bottom', fontsize=11)

        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'performance_by_source.png'), dpi=300)
        plt.close()
        print(f"✅ Grafic salvat: {output_dir}/performance_by_source.png")


def save_error_analysis(errors_df, output_csv):
    """Salvează analiza în CSV"""
    errors_df.to_csv(output_csv, index=False, encoding='utf-8')
    print(f"✅ Analiză CSV salvată: {output_csv}")


def main():
    print("="*80)
    print("🔍 ANALIZĂ ERORI ASR")
    print("="*80)

    # 1. Încarcă predicții
    print(f"\n📂 Încărcare predicții din: {PREDICTIONS_FILE}")
    predictions_data = load_predictions(PREDICTIONS_FILE)
    print(f"   Total predicții: {len(predictions_data['predictions'])}")

    # 2. Calculează erori per segment
    print("\n📊 Calculare WER per segment...")
    errors_list = calculate_per_segment_errors(predictions_data)
    errors_df = pd.DataFrame(errors_list)

    # 3. Categorizează erori
    categories = categorize_errors(errors_df)

    # 4. Identifică pattern-uri
    patterns = identify_error_patterns(errors_df)

    # 5. Afișează analiza
    print_analysis(errors_df, categories, patterns, predictions_data)

    # 6. Creează vizualizări
    print("📊 Generare grafice...")
    create_visualizations(errors_df, OUTPUT_PLOTS)

    # 7. Salvează CSV
    save_error_analysis(errors_df, OUTPUT_CSV)

    # 8. Recomandări
    print("\n💡 Recomandări:")
    if predictions_data['metrics']['wer'] < 15:
        print("   ✅ WER excelent! Model-ul funcționează foarte bine.")
        print("   💡 Fine-tuning-ul ar putea aduce îmbunătățiri minore.")
    elif predictions_data['metrics']['wer'] < 25:
        print("   ✅ WER bun. Fine-tuning-ul poate îmbunătăți performanța.")
        print("   💡 Focalizează-te pe segmentele cu erori severe.")
    else:
        print("   ⚠️  WER ridicat. Posibile cauze:")
        print("      - Dataset-ul e prea diferit de datele de antrenare Whisper")
        print("      - Erori în transcrierile din manifest (ground truth)")
        print("      - Accent foarte specific sau terminologie rară")

    print("\n📝 Următorii pași:")
    print(f"   1. Analizează graficele din: {OUTPUT_PLOTS}")
    print(f"   2. Revizuiește segmentele problematice din CSV")
    print(f"   3. Documentează rezultatele în: results/RAPORT_MODEL.md")
    print(f"   4. (Opțional) Testează fine-tuning pentru îmbunătățiri\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Eroare: {e}")
        import traceback
        traceback.print_exc()
