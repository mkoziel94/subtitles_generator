import os
import sys
import argparse

# Ensure UTF-8 output encoding on Windows terminals
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ensure FFmpeg is in PATH for Whisper and VideoProcessor
try:
    import imageio_ffmpeg
    import shutil
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    ffmpeg_dir = os.path.dirname(ffmpeg_exe)
    standard_ffmpeg = os.path.join(ffmpeg_dir, "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg")
    if not os.path.exists(standard_ffmpeg):
        shutil.copyfile(ffmpeg_exe, standard_ffmpeg)
    if ffmpeg_dir not in os.environ.get("PATH", ""):
        os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ.get("PATH", "")
except Exception:
    pass

from app.manager import BatchSubtitleManager

WHISPER_MODELS = {
    "1": "base",
    "2": "small",
    "3": "medium",
    "4": "large-v3"
}

def sanitize_path(raw_path: str) -> str:
    """Cleans up paths pasted or dragged into Windows terminals."""
    return raw_path.strip().strip('"').strip("'").strip()

def prompt_model_selection() -> str:
    """Prompts user to select Whisper model."""
    print("\n🧠 Wybierz model rozpoznawania mowy (Whisper):")
    print("  [1] base     ⚡ Błyskawiczny (~1-2 min na odcinek) [Domyślny]")
    print("  [2] small    🚀 Bardzo szybki, wyższa dokładność")
    print("  [3] medium   🎯 Wysoka precyzja (Zalecany dla RTX 5080)")
    print("  [4] large-v3 🏆 Maksymalna jakość i dokładność")
    
    choice = input("Twój wybór [1]: ").strip()
    return WHISPER_MODELS.get(choice, "base")

def run_interactive_menu(root_dir: str):
    default_input = os.path.join(root_dir, "input_videos")
    default_output = os.path.join(root_dir, "output")
    os.makedirs(default_input, exist_ok=True)
    os.makedirs(default_output, exist_ok=True)

    print("=" * 60)
    print("🎬  AI Video Subtitle Suite (GPU Accelerated)")
    print("=" * 60)
    print("Wybierz źródło wideo:")
    print("  [1] Domyślny folder 'input_videos/'")
    print("  [2] Wskaż własny folder z filmami")
    print("  [3] Wybierz pojedynczy plik wideo (lub przeciągnij plik tutaj)")
    print("  [0] Wyjście")
    
    choice = input("\nTwój wybór [1]: ").strip()
    
    if choice == "0":
        print("Do widzenia!")
        return

    source = ""
    if choice == "2":
        path_input = input("\n📁 Podaj ścieżkę do folderu (lub przeciągnij go tutaj): ")
        source = sanitize_path(path_input)
        if not os.path.isdir(source):
            print(f"❌ Folder '{source}' nie istnieje!")
            return
    elif choice == "3":
        path_input = input("\n🎬 Podaj ścieżkę do pliku wideo (lub przeciągnij go tutaj): ")
        source = sanitize_path(path_input)
        if not os.path.isfile(source):
            print(f"❌ Plik '{source}' nie istnieje!")
            return
    else:
        source = default_input

    model_name = prompt_model_selection()

    try:
        manager = BatchSubtitleManager(source=source, output_dir=default_output, model_name=model_name)
        manager.process_all()
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {e}")

def main():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    default_output = os.path.join(root_dir, "output")

    # Support CLI arguments: python main.py <path> [--model <model>]
    if len(sys.argv) > 1:
        parser = argparse.ArgumentParser(description="AI Video Subtitle Suite")
        parser.add_argument("source", nargs="?", default=None, help="Path to video file or folder")
        parser.add_argument("--model", default="base", choices=["base", "small", "medium", "large-v3"], help="Whisper model")
        parser.add_argument("--output", default=default_output, help="Output directory")
        args = parser.parse_args()

        if args.source:
            source = sanitize_path(args.source)
            if not os.path.exists(source):
                print(f"❌ Ścieżka '{source}' nie istnieje!")
                return
            manager = BatchSubtitleManager(source=source, output_dir=args.output, model_name=args.model)
            manager.process_all()
            return

    # Interactive mode
    run_interactive_menu(root_dir)

if __name__ == "__main__":
    main()