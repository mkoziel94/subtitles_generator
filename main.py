import os
from app.manager import BatchSubtitleManager

def main():
    # Setup paths relative to main.py
    root_dir = os.path.dirname(os.path.abspath(__file__))
    input_folder = os.path.join(root_dir, "input_videos")
    output_folder = os.path.join(root_dir, "output")

    # Ensure input folder exists
    if not os.path.exists(input_folder):
        os.makedirs(input_folder)
        print(f"📁 Created 'input_videos' folder. Drop your .mp4 files there and restart.")
        return

    try:
        # Create manager and call the CORRECT method name
        manager = BatchSubtitleManager(input_folder, output_folder)
        manager.process_all()
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {e}")

if __name__ == "__main__":
    main()