"""
Script to download and setup DDxPlus dataset from Figshare
DDxPlus: Diagnostic Dataset from Retrospective Records
"""

import os
import json
import csv
import zipfile
import urllib.request
from pathlib import Path
from typing import Dict, List, Tuple

class DDxPlusDownloader:
    """Download and prepare DDxPlus dataset for Mr.DoctorIA"""
    
    # Figshare URLs (English version - more recent)
    URLS = {
        'evidences': 'https://figshare.com/ndownloader/files/37606522',  # release_evidences.json
        'conditions': 'https://figshare.com/ndownloader/files/37606528',  # release_conditions.json
        'train': 'https://figshare.com/ndownloader/files/37606534',      # release_train_patients.zip
        'validate': 'https://figshare.com/ndownloader/files/37606540',   # release_validate_patients.zip
        'test': 'https://figshare.com/ndownloader/files/37606546',       # release_test_patients.zip
    }
    
    def __init__(self, data_dir: str = None):
        """Initialize downloader
        
        Args:
            data_dir: Directory to store DDxPlus data (default: ./data/ddxplus)
        """
        if data_dir is None:
            data_dir = Path(__file__).parent.parent.parent / "data" / "ddxplus"
        
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
    def download_file(self, url: str, filename: str) -> str:
        """Download file from URL
        
        Args:
            url: URL to download from
            filename: Local filename to save as
            
        Returns:
            Path to downloaded file
        """
        filepath = self.data_dir / filename
        
        if filepath.exists():
            print(f"✓ File already exists: {filename}")
            return str(filepath)
        
        print(f"⬇ Downloading {filename}...")
        try:
            urllib.request.urlretrieve(url, filepath)
            print(f"✓ Downloaded: {filename}")
            return str(filepath)
        except Exception as e:
            print(f"✗ Error downloading {filename}: {e}")
            raise
    
    def extract_zip(self, zippath: str, extract_dir: str = None) -> str:
        """Extract ZIP file
        
        Args:
            zippath: Path to ZIP file
            extract_dir: Directory to extract to (default: parent of ZIP)
            
        Returns:
            Path to extracted directory
        """
        if extract_dir is None:
            extract_dir = self.data_dir
        
        print(f"↗ Extracting {Path(zippath).name}...")
        with zipfile.ZipFile(zippath, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        print(f"✓ Extracted to {extract_dir}")
        return str(extract_dir)
    
    def download_all(self) -> Dict[str, str]:
        """Download all DDxPlus files
        
        Returns:
            Dictionary with paths to downloaded files
        """
        files = {}
        
        print("=" * 60)
        print("DDxPlus Dataset Downloader for Mr.DoctorIA")
        print("=" * 60)
        
        # Download JSON metadata
        print("\n[1/5] Downloading evidences metadata...")
        files['evidences'] = self.download_file(
            self.URLS['evidences'],
            'release_evidences.json'
        )
        
        print("\n[2/5] Downloading conditions metadata...")
        files['conditions'] = self.download_file(
            self.URLS['conditions'],
            'release_conditions.json'
        )
        
        # Download patient data (ZIPs)
        print("\n[3/5] Downloading training patients...")
        train_zip = self.download_file(
            self.URLS['train'],
            'release_train_patients.zip'
        )
        self.extract_zip(train_zip)
        files['train'] = str(self.data_dir / 'release_train_patients.csv')
        
        print("\n[4/5] Downloading validation patients...")
        validate_zip = self.download_file(
            self.URLS['validate'],
            'release_validate_patients.zip'
        )
        self.extract_zip(validate_zip)
        files['validate'] = str(self.data_dir / 'release_validate_patients.csv')
        
        print("\n[5/5] Downloading test patients...")
        test_zip = self.download_file(
            self.URLS['test'],
            'release_test_patients.zip'
        )
        self.extract_zip(test_zip)
        files['test'] = str(self.data_dir / 'release_test_patients.csv')
        
        print("\n" + "=" * 60)
        print("✓ DDxPlus download complete!")
        print("=" * 60)
        
        return files
    
    def load_evidences(self, filepath: str) -> Dict:
        """Load evidences metadata"""
        print(f"\n📖 Loading evidences from {Path(filepath).name}...")
        with open(filepath, 'r') as f:
            evidences = json.load(f)
        print(f"✓ Loaded {len(evidences)} evidences")
        return evidences
    
    def load_conditions(self, filepath: str) -> Dict:
        """Load conditions metadata"""
        print(f"\n📖 Loading conditions from {Path(filepath).name}...")
        with open(filepath, 'r') as f:
            conditions = json.load(f)
        print(f"✓ Loaded {len(conditions)} conditions")
        return conditions
    
    def load_patients_csv(self, filepath: str, limit: int = None) -> List[Dict]:
        """Load patients from CSV
        
        Args:
            filepath: Path to CSV file
            limit: Maximum number of patients to load (None = all)
            
        Returns:
            List of patient records
        """
        print(f"\n👥 Loading patients from {Path(filepath).name}...")
        patients = []
        
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                if limit and i >= limit:
                    break
                
                # Parse list fields
                row['EVIDENCES'] = json.loads(row['EVIDENCES'])
                row['DIFFERENTIAL_DIAGNOSIS'] = json.loads(
                    row['DIFFERENTIAL_DIAGNOSIS']
                )
                
                patients.append(row)
        
        print(f"✓ Loaded {len(patients)} patients")
        return patients
    
    def get_statistics(self) -> Dict:
        """Get dataset statistics"""
        stats = {
            'evidences': {
                'total': 223,
                'symptoms': 110,
                'antecedents': 113,
                'by_type': {
                    'binary': 208,
                    'categorical': 10,
                    'multi_choice': 5
                }
            },
            'conditions': '100+',
            'patients': {
                'train': 4702,
                'validate': 1659,
                'test': 'variable'
            },
            'languages': ['English', 'French'],
            'data_types': ['AGE', 'SEX', 'PATHOLOGY', 'EVIDENCES', 
                          'INITIAL_EVIDENCE', 'DIFFERENTIAL_DIAGNOSIS']
        }
        return stats


if __name__ == "__main__":
    # Download all DDxPlus data
    downloader = DDxPlusDownloader()
    
    # Download files
    files = downloader.download_all()
    
    # Load and verify
    evidences = downloader.load_evidences(files['evidences'])
    conditions = downloader.load_conditions(files['conditions'])
    
    train_patients = downloader.load_patients_csv(files['train'], limit=10)
    
    print("\n" + "=" * 60)
    print("Sample Patient Record:")
    print("=" * 60)
    if train_patients:
        import pprint
        pprint.pprint(train_patients[0])
    
    print("\n" + "=" * 60)
    print("Dataset Statistics:")
    print("=" * 60)
    import pprint
    pprint.pprint(downloader.get_statistics())
