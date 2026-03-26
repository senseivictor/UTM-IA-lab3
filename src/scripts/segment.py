import os
from pydub import AudioSegment
from pydub.silence import split_on_silence

# --- CONFIGURARE BATCH ---
FOLDER_INTRARE = "src/data/raw"      # Folderul unde pui toate fisierele de 13 min
FOLDER_OUTPUT = "src/data/processed"    # Unde se vor salva segmentele
EXTENSII_SUPORTATE = (".wav", ".mp3", ".mp4", ".m4a")

# --- FUNCTIA 1: STANDARDIZARE ---
def standardize_audio(input_path, temp_output_path):
    """Converteste un singur fisier la 16kHz, Mono, 16-bit."""
    try:
        audio = AudioSegment.from_file(input_path)
        audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
        audio.export(temp_output_path, format="wav")
        return True
    except Exception as e:
        print(f"      [EROARE] Converstie esuata pentru {input_path}: {e}")
        return False

# --- FUNCTIA 2: SEGMENTARE ---
def segment_audio(standardized_file_path, video_name, final_output_root):
    """Taie fisierul standardizat in bucati mici si le salveaza intr-un folder dedicat."""
    # Cream un subfolder pentru fiecare video in parte
    video_output_folder = os.path.join(final_output_root, video_name)
    if not os.path.exists(video_output_folder):
        os.makedirs(video_output_folder)

    try:
        audio = AudioSegment.from_wav(standardized_file_path)
        
        # Detectam pauzele de minim 700ms
        chunks = split_on_silence(
            audio, 
            min_silence_len=700, 
            silence_thresh=audio.dBFS-14, 
            keep_silence=400
        )

        count = 0
        for i, chunk in enumerate(chunks):
            if len(chunk) > 2000: # Pastram doar segmentele peste 2 secunde
                nume_segment = f"{video_name}_seg_{i:03d}.wav"
                cale_finala = os.path.join(video_output_folder, nume_segment)
                chunk.export(cale_finala, format="wav")
                count += 1
        return count
    except Exception as e:
        print(f"      [EROARE] Segmentare esuata pentru {video_name}: {e}")
        return 0

# --- EXECUTIE BATCH ---
if __name__ == "__main__":
    if not os.path.exists(FOLDER_INTRARE):
        os.makedirs(FOLDER_INTRARE)
        print(f"⚠️ Folderul '{FOLDER_INTRARE}' a fost creat. Pune fisierele audio acolo si ruleaza din nou.")
    
    # Lista de fisiere din folderul de intrare
    fisiere = [f for f in os.listdir(FOLDER_INTRARE) if f.lower().endswith(EXTENSII_SUPORTATE)]
    
    if not fisiere:
        print("Empty batch. Nu am gasit fisiere audio/video in folderul de intrare.")
    else:
        print(f"🚀 Incep procesarea a {len(fisiere)} fisiere...\n")
        
        for fisier in fisiere:
            cale_completa = os.path.join(FOLDER_INTRARE, fisier)
            nume_fara_extensie = os.path.splitext(fisier)[0]
            fisier_temp = f"temp_{nume_fara_extensie}.wav"
            
            print(f"📦 Procesez: {fisier}")
            
            # Pas 1: Standardizam
            if standardize_audio(cale_completa, fisier_temp):
                # Pas 2: Segmentam
                nr_segmente = segment_audio(fisier_temp, nume_fara_extensie, FOLDER_OUTPUT)
                print(f"   ✅ Finalizat: {nr_segmente} segmente generate.")
                
                # Stergem fisierul temporar
                if os.path.exists(fisier_temp):
                    os.remove(fisier_temp)
            print("-" * 30)

        print(f"\n✨ Toate fisierele au fost procesate! Verifica folderul '{FOLDER_OUTPUT}'.")