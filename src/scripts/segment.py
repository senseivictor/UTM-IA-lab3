import os
import sys
from pydub import AudioSegment
from pydub.silence import split_on_silence

# --- CONFIGURARE BATCH ---
FOLDER_INTRARE = "src/data/raw"      # Folderul cu fișierele brute (v1.mp3, v2.mp4, etc.)
FOLDER_OUTPUT = "src/data/processed"    # Unde se vor salva folderele cu segmente
EXTENSII_SUPORTATE = (".wav", ".mp3", ".mp4", ".m4a")

# --- FUNCTIA 1: STANDARDIZARE ---
def standardize_audio(input_path, temp_output_path):
    """Convertește un singur fișier la 16kHz, Mono, 16-bit pentru compatibilitate ASR."""
    try:
        audio = AudioSegment.from_file(input_path)
        audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
        audio.export(temp_output_path, format="wav")
        return True
    except Exception as e:
        print(f"      [EROARE] Conversie eșuată pentru {input_path}: {e}")
        return False

# --- FUNCTIA 2: SEGMENTARE ---
def segment_audio(standardized_file_path, video_name, final_output_root):
    """Taie fișierul în bucăți între 2s și 15s bazat pe liniște."""
    video_output_folder = os.path.join(final_output_root, video_name)
    if not os.path.exists(video_output_folder):
        os.makedirs(video_output_folder)

    try:
        audio = AudioSegment.from_wav(standardized_file_path)
        
        # Detectăm pauzele de minim 700ms. 
        # silence_thresh: tot ce e sub -14dB față de medie e considerat liniște.
        chunks = split_on_silence(
            audio, 
            min_silence_len=700, 
            silence_thresh=audio.dBFS-14, 
            keep_silence=400
        )

        count = 0
        skipped_long = 0
        skipped_short = 0

        for chunk in chunks:
            durata_ms = len(chunk)
            
            # FILTRU CRITIC: între 2 secunde și 15 secunde
            if 2000 <= durata_ms <= 15000:
                nume_segment = f"{video_name}_seg_{count:03d}.wav"
                cale_finala = os.path.join(video_output_folder, nume_segment)
                chunk.export(cale_finala, format="wav")
                count += 1
            elif durata_ms > 15000:
                skipped_long += 1
            else:
                skipped_short += 1

        # Afișăm un scurt raport pentru fișierul curent
        if skipped_long > 0:
            print(f"      [!] Atenție: {skipped_long} segmente ignorate (peste 15s).")
        if skipped_short > 0:
            print(f"      [i] Info: {skipped_short} segmente ignorate (sub 2s).")
            
        return count
    except Exception as e:
        print(f"      [EROARE] Segmentare eșuată pentru {video_name}: {e}")
        return 0

# --- EXECUTIE BATCH ---
if __name__ == "__main__":
    # Creăm folderele dacă nu există
    for d in [FOLDER_INTRARE, FOLDER_OUTPUT]:
        if not os.path.exists(d):
            os.makedirs(d)

    fisiere = [f for f in os.listdir(FOLDER_INTRARE) if f.lower().endswith(EXTENSII_SUPORTATE)]
    
    if not fisiere:
        print(f"--- Batch gol. Pune fișierele audio/video în '{FOLDER_INTRARE}' ---")
    else:
        print(f"🚀 Încep procesarea a {len(fisiere)} fișiere...\n")
        
        for fisier in fisiere:
            cale_completa = os.path.join(FOLDER_INTRARE, fisier)
            nume_fara_extensie = os.path.splitext(fisier)[0]
            fisier_temp = f"temp_{nume_fara_extensie}.wav"
            
            print(f"📦 Procesez: {fisier}")
            
            # 1. Standardizare (16kHz, Mono)
            if standardize_audio(cale_completa, fisier_temp):
                
                # 2. Segmentare (Filtru 2s - 15s)
                nr_segmente = segment_audio(fisier_temp, nume_fara_extensie, FOLDER_OUTPUT)
                print(f"   ✅ Finalizat: {nr_segmente} segmente salvate în '{nume_fara_extensie}/'")
                
                # 3. Curățenie (ștergem fișierul temporar de 16kHz)
                if os.path.exists(fisier_temp):
                    os.remove(fisier_temp)
            
            print("-" * 40)

        print(f"\n✨ Gata! Datele sunt pregătite în '{FOLDER_OUTPUT}'.")