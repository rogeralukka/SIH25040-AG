import os
import glob

files = glob.glob("public/hero_frames/*.png")
total = sum(os.path.getsize(f) for f in files)
print(f"Total size: {total / (1024*1024):.2f} MB across {len(files)} PNG frames")
if files:
    avg = total / len(files) / 1024
    print(f"Average frame size: {avg:.2f} KB")
