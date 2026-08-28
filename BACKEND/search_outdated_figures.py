import os
import re

def scan_files():
    print("=== SCANNING FOR OUTDATED NUMBERS OR 296 IN PROJECT CODE ===")
    targets = [
        "../FRONTEND/app",
        "../FRONTEND/components",
        "../FRONTEND/lib",
        "app",
    ]
    found = []
    for t in targets:
        for root, dirs, files in os.walk(t):
            if "node_modules" in root or ".next" in root or "__pycache__" in root:
                continue
            for f in files:
                if f.endswith((".tsx", ".ts", ".jsx", ".js", ".json", ".py", ".md")):
                    p = os.path.join(root, f)
                    with open(p, "r", encoding="utf-8", errors="ignore") as fp:
                        content = fp.read()
                        if "296" in content or "296,886" in content or "296886" in content:
                            found.append(p)
                            print(f"Found '296' in {p}")

    if not found:
        print("[OK] ZERO instances of outdated 296,886 found in source code!")
    else:
        print(f"Found in {len(found)} files. Let's inspect them.")

if __name__ == "__main__":
    scan_files()
