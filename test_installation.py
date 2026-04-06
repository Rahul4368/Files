#!/usr/bin/env python3
"""
Installation Test Script
Verifies all dependencies are correctly installed
"""

import sys
import importlib
from pathlib import Path

# Color codes
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def check_module(module_name, package_name=None):
    """Check if a module is installed"""
    package_name = package_name or module_name
    
    try:
        mod = importlib.import_module(module_name)
        version = getattr(mod, '__version__', 'unknown')
        print(f"{GREEN}✓{RESET} {package_name:<30} {version}")
        return True
    except ImportError:
        print(f"{RED}✗{RESET} {package_name:<30} NOT INSTALLED")
        return False


def check_file(filepath, description):
    """Check if a file exists"""
    if Path(filepath).exists():
        print(f"{GREEN}✓{RESET} {description:<30} {filepath}")
        return True
    else:
        print(f"{RED}✗{RESET} {description:<30} {filepath}")
        return False


def check_directory(dirpath, description):
    """Check if a directory exists"""
    if Path(dirpath).exists():
        print(f"{GREEN}✓{RESET} {description:<30} {dirpath}")
        return True
    else:
        print(f"{YELLOW}⚠{RESET} {description:<30} {dirpath} (will be created)")
        return False


def main():
    print("\n" + "="*70)
    print(f"{BLUE}Installation Verification Test{RESET}")
    print("="*70 + "\n")
    
    results = {
        'python': False,
        'packages': 0,
        'files': 0,
        'directories': 0
    }
    
    # Python version
    print(f"{BLUE}[1] Python Version{RESET}")
    py_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    if sys.version_info >= (3, 8):
        print(f"{GREEN}✓{RESET} Python {py_version}")
        results['python'] = True
    else:
        print(f"{RED}✗{RESET} Python {py_version} (3.8+ required)")
    print()
    
    # Core packages
    print(f"{BLUE}[2] Core Packages{RESET}")
    packages = [
        ('cv2', 'OpenCV'),
        ('torch', 'PyTorch'),
        ('torchvision', 'Torchvision'),
        ('numpy', 'NumPy'),
        ('pandas', 'Pandas'),
        ('scipy', 'SciPy'),
        ('yolov5', 'YOLOv5'),
        ('streamlit', 'Streamlit'),
        ('PIL', 'Pillow'),
        ('matplotlib', 'Matplotlib'),
        ('sklearn', 'Scikit-learn'),
        ('tqdm', 'tqdm'),
    ]
    
    for module, name in packages:
        if check_module(module, name):
            results['packages'] += 1
    print()
    
    # Project files
    print(f"{BLUE}[3] Project Files{RESET}")
    files = [
        ('main.py', 'Main pipeline'),
        ('tracking.py', 'Tracking module'),
        ('utils.py', 'Utilities'),
        ('config.py', 'Configuration'),
        ('app.py', 'Streamlit app'),
        ('requirements.txt', 'Requirements'),
        ('README.md', 'Documentation'),
        ('QUICKSTART_VS_CODE.md', 'Quick start guide'),
    ]
    
    for filepath, description in files:
        if check_file(filepath, description):
            results['files'] += 1
    print()
    
    # Project directories
    print(f"{BLUE}[4] Project Directories{RESET}")
    directories = [
        ('sample_videos', 'Sample videos'),
        ('outputs', 'Output directory'),
        ('logs', 'Logs directory'),
    ]
    
    for dirpath, description in directories:
        if check_directory(dirpath, description):
            results['directories'] += 1
        else:
            # Create missing directories
            Path(dirpath).mkdir(parents=True, exist_ok=True)
    print()
    
    # GPU check
    print(f"{BLUE}[5] GPU Support{RESET}")
    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            print(f"{GREEN}✓{RESET} CUDA Available           {gpu_name}")
            print(f"{GREEN}✓{RESET} CUDA Version             {torch.version.cuda}")
        else:
            print(f"{YELLOW}⚠{RESET} CUDA Not Available       (CPU mode only)")
    except Exception as e:
        print(f"{RED}✗{RESET} GPU Check Failed          {str(e)}")
    print()
    
    # Test YOLOv5 loading
    print(f"{BLUE}[6] YOLOv5 Model Loading{RESET}")
    try:
        import yolov5
        print(f"{YELLOW}⏳{RESET} Loading YOLOv5n model...", end="", flush=True)
        model = yolov5.load("yolov5n.pt", device='cpu')
        print(f"\r{GREEN}✓{RESET} YOLOv5 Model Loaded")
    except Exception as e:
        print(f"\r{RED}✗{RESET} YOLOv5 Loading Failed     {str(e)}")
    print()
    
    # Summary
    print("="*70)
    print(f"{BLUE}Installation Summary{RESET}")
    print("="*70)
    
    total_checks = len(packages) + len(files) + len(directories) + 1  # +1 for python
    total_passed = results['python'] + results['packages'] + results['files'] + results['directories']
    
    print(f"\nPython Version:        {GREEN}✓{RESET}" if results['python'] else f"\nPython Version:        {RED}✗{RESET}")
    print(f"Packages Installed:    {GREEN}{results['packages']}/{len(packages)}{RESET}")
    print(f"Project Files:         {GREEN}{results['files']}/{len(files)}{RESET}")
    print(f"Project Directories:   {GREEN}{results['directories']}/{len(directories)}{RESET}")
    
    print(f"\nTotal:                 {total_passed}/{total_checks} ✓\n")
    
    if total_passed == total_checks:
        print(f"{GREEN}✓✓✓ All checks passed! You're ready to run! ✓✓✓{RESET}\n")
        print("Next steps:")
        print(f"  1. Add your video to: {YELLOW}sample_videos/input.mp4{RESET}")
        print(f"  2. Run dashboard:      {YELLOW}streamlit run app.py{RESET}")
        print(f"  3. Or run CLI:         {YELLOW}python main.py{RESET}\n")
        return 0
    else:
        print(f"{RED}✗ Some checks failed. See above for details.{RESET}\n")
        print("Missing items:")
        if not results['python']:
            print(f"  - {RED}Python 3.8+ required{RESET}")
        if results['packages'] < len(packages):
            print(f"  - {RED}Missing Python packages{RESET}")
        if results['files'] < len(files):
            print(f"  - {RED}Missing project files{RESET}")
        print(f"\nTry running: {YELLOW}pip install -r requirements.txt{RESET}\n")
        return 1


if __name__ == '__main__':
    try:
        exit_code = main()
    except Exception as e:
        print(f"\n{RED}Unexpected error: {e}{RESET}\n")
        import traceback
        traceback.print_exc()
        exit_code = 1
    
    sys.exit(exit_code)
