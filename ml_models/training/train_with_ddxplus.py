"""
Train ML Models with Real DDxPlus Clinical Data
Complete pipeline from database to trained model with results visualization
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import json
from typing import Tuple, List, Dict, Optional
import warnings
warnings.filterwarnings('ignore')

# Setup paths
backend_path = Path(__file__).parent.parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.database_models import ClinicalCase, Evidence, CaseEvidence, Condition
from app.database import DATABASE_URL

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix, classification_report, roc_auc_score, 
    roc_curve, auc, precision_recall_curve, f1_score
)
import matplotlib.pyplot as plt
import seaborn as sns
import joblib


class DDxPlusModelTrainer:
    """Train diagnostic models with DDxPlus clinical data"""
    
    def __init__(self, db_url: str = DATABASE_URL):
        """Initialize trainer with database connection"""
        self.engine = create_engine(db_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.db = self.SessionLocal()
        
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.models = {}
        self.results = {}
        self.evidence_encoder = None
        self.label_encoder = LabelEncoder()
        
    def load_clinical_cases(self, data_split: str = "train", limit: Optional[int] = None) -> pd.DataFrame:
        """Load clinical cases from DDxPlus database
        
        Args:
            data_split: "train", "validation", or "test"
            limit: Maximum number of cases to load
            
        Returns:
            DataFrame with case data
        """
        print(f"\n📥 Loading clinical cases from database ({data_split})...")
        
        query = self.db.query(ClinicalCase).filter(
            ClinicalCase.data_split == data_split
        )
        
        if limit:
            query = query.limit(limit)
        
        cases = query.all()
        print(f"✓ Loaded {len(cases)} cases")
        
        data = []
        for case in cases:
            data.append({
                'case_id': case.case_id,
                'age': case.age,
                'gender': case.gender,
                'pathology': case.pathology_name,
                'evidence_ids': case.evidence_ids,
                'differential_diagnosis': case.differential_diagnosis,
                'data_split': case.data_split
            })
        
        return pd.DataFrame(data)
    
    def extract_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, List[str]]:
        """Extract features from clinical cases
        
        Args:
            df: DataFrame with clinical cases
            
        Returns:
            (Features array, Feature names)
        """
        print(f"\n🔬 Extracting features from {len(df)} cases...")
        
        # Get all unique evidences
        all_evidences = self.db.query(Evidence).all()
        evidence_dict = {e.evidence_id: e.id for e in all_evidences}
        evidence_names = {e.evidence_id: e.name for e in all_evidences}
        
        print(f"✓ Found {len(evidence_dict)} unique evidences")
        
        # Create feature matrix (binary: has symptom or not)
        features = []
        feature_names = []
        
        # Sort evidences for consistency
        sorted_evidence = sorted(evidence_dict.keys())
        feature_names = sorted_evidence
        
        for idx, row in df.iterrows():
            evidence_ids = row['evidence_ids'] if isinstance(row['evidence_ids'], list) else []
            
            # Create feature vector
            feature_vector = []
            for evidence_id in sorted_evidence:
                # Check if this evidence is in the case
                has_evidence = 1 if evidence_id in evidence_ids else 0
                feature_vector.append(has_evidence)
            
            features.append(feature_vector)
        
        X = np.array(features)
        print(f"✓ Feature matrix shape: {X.shape}")
        print(f"  Features (symptoms): {len(feature_names)}")
        print(f"  Samples (cases): {X.shape[0]}")
        
        return X, feature_names
    
    def prepare_data(
        self, 
        train_split: str = "train",
        test_split: str = "validation",
        train_limit: Optional[int] = None,
        test_limit: Optional[int] = None,
        test_size: float = 0.2
    ):
        """Prepare training and test data
        
        Args:
            train_split: Data split to use for training
            test_split: Data split to use for testing (if None, split train data)
            train_limit: Limit training cases
            test_limit: Limit test cases
            test_size: Test size if splitting same dataset
        """
        print("\n" + "="*70)
        print("PREPARING DATA FOR TRAINING")
        print("="*70)
        
        # Load training data
        df_train = self.load_clinical_cases(data_split=train_split, limit=train_limit)
        
        # Load test data (if using separate split) or split from train
        if test_split:
            df_test = self.load_clinical_cases(data_split=test_split, limit=test_limit)
            print(f"\nUsing separate test set ({test_split}): {len(df_test)} cases")
        else:
            df_train, df_test = train_test_split(
                df_train, test_size=test_size, random_state=42, stratify=df_train['pathology']
            )
            print(f"\nSplit training data: train={len(df_train)}, test={len(df_test)}")
        
        # Extract features
        X_train, self.feature_names = self.extract_features(df_train)
        X_test, _ = self.extract_features(df_test)
        
        # Encode labels (pathology names → numbers)
        print(f"\n🏷️  Encoding labels...")
        y_train = self.label_encoder.fit_transform(df_train['pathology'])
        y_test = self.label_encoder.transform(df_test['pathology'])
        
        num_classes = len(self.label_encoder.classes_)
        print(f"✓ {num_classes} unique diagnoses (classes)")
        print(f"  Classes: {list(self.label_encoder.classes_[:10])}{'...' if num_classes > 10 else ''}")
        
        # Show class distribution
        unique, counts = np.unique(y_train, return_counts=True)
        print(f"\n📊 Training set class distribution:")
        total_count = int(np.sum(counts))
        for cls, count in sorted(zip(unique, counts), key=lambda x: x[1], reverse=True)[:5]:
            diagnosis = self.label_encoder.classes_[cls]
            pct = 100 * count / total_count
            print(f"   {diagnosis}: {count} cases ({pct:.1f}%)")
        
        self.X_train = X_train
        self.X_test = X_test
        self.y_train = y_train
        self.y_test = y_test
        self.df_train = df_train
        self.df_test = df_test
        
        return X_train, X_test, y_train, y_test
    
    def train_models(self, model_configs: Optional[Dict] = None):
        """Train multiple models for comparison
        
        Args:
            model_configs: Dictionary of model configurations
        """
        if model_configs is None:
            model_configs = {
                'Random Forest': {
                    'model': RandomForestClassifier(
                        n_estimators=100,
                        max_depth=20,
                        random_state=42,
                        n_jobs=-1,
                        class_weight='balanced'
                    ),
                    'type': 'ensemble'
                },
                'Gradient Boosting': {
                    'model': GradientBoostingClassifier(
                        n_estimators=100,
                        max_depth=5,
                        learning_rate=0.1,
                        random_state=42
                    ),
                    'type': 'ensemble'
                },
                'Logistic Regression': {
                    'model': LogisticRegression(
                        max_iter=1000,
                        random_state=42,
                        n_jobs=-1,
                        class_weight='balanced'
                    ),
                    'type': 'linear'
                }
            }
        
        print("\n" + "="*70)
        print("TRAINING MODELS")
        print("="*70)
        
        for model_name, config in model_configs.items():
            print(f"\n🔧 Training {model_name}...")
            
            model = config['model']
            model.fit(self.X_train, self.y_train)
            
            self.models[model_name] = model
            print(f"✓ {model_name} trained")
    
    def evaluate_models(self) -> Dict:
        """Evaluate all trained models
        
        Returns:
            Dictionary with evaluation results
        """
        # Type guard: ensure data is prepared
        assert self.y_test is not None, "y_test must be set before evaluating"
        
        print("\n" + "="*70)
        print("EVALUATING MODELS")
        print("="*70)
        
        for model_name, model in self.models.items():
            print(f"\n📊 Evaluating {model_name}...")
            
            # Predictions
            y_pred_train = model.predict(self.X_train)
            y_pred_test = model.predict(self.X_test)
            
            # Probabilities (for AUC, only if binary classification)
            y_pred_proba_test = model.predict_proba(self.X_test)
            
            # Metrics
            train_accuracy = (y_pred_train == self.y_train).mean()
            test_accuracy = (y_pred_test == self.y_test).mean()
            
            # Weighted metrics (for multiclass)
            precision = self._calculate_metric(self.y_test, y_pred_test, 'precision')
            recall = self._calculate_metric(self.y_test, y_pred_test, 'recall')
            f1 = self._calculate_metric(self.y_test, y_pred_test, 'f1')
            
            results = {
                'train_accuracy': train_accuracy,
                'test_accuracy': test_accuracy,
                'precision': precision,
                'recall': recall,
                'f1': f1,
                'y_pred': y_pred_test,
                'y_pred_proba': y_pred_proba_test,
                'predictions_train': y_pred_train
            }
            
            self.results[model_name] = results
            
            print(f"\n  📈 Results for {model_name}:")
            print(f"     Train Accuracy: {train_accuracy:.4f}")
            print(f"     Test Accuracy:  {test_accuracy:.4f}")
            print(f"     Precision:      {precision:.4f}")
            print(f"     Recall:         {recall:.4f}")
            print(f"     F1-Score:       {f1:.4f}")
        
        return self.results
    
    def _calculate_metric(self, y_true, y_pred, metric_name):
        """Calculate metric for multiclass classification"""
        from sklearn.metrics import precision_score, recall_score, f1_score
        
        try:
            if metric_name == 'precision':
                return precision_score(y_true, y_pred, average='weighted', zero_division=0)
            elif metric_name == 'recall':
                return recall_score(y_true, y_pred, average='weighted', zero_division=0)
            elif metric_name == 'f1':
                return f1_score(y_true, y_pred, average='weighted', zero_division=0)
        except:
            return 0.0
    
    def print_detailed_report(self):
        """Print detailed evaluation report"""
        # Type guard: ensure y_test is not None
        assert self.y_test is not None, "y_test must be set before generating report"
        
        print("\n" + "="*70)
        print("DETAILED EVALUATION REPORT")
        print("="*70)
        
        for model_name, results in self.results.items():
            print(f"\n\n{'='*70}")
            print(f"MODEL: {model_name}")
            print(f"{'='*70}")
            
            y_pred = results['y_pred']
            
            print(f"\n✅ ACCURACY")
            print(f"   Train: {results['train_accuracy']:.4f}")
            print(f"   Test:  {results['test_accuracy']:.4f}")
            
            print(f"\n📊 WEIGHTED AVERAGES (multiclass)")
            print(f"   Precision: {results['precision']:.4f}")
            print(f"   Recall:    {results['recall']:.4f}")
            print(f"   F1-Score:  {results['f1']:.4f}")
            
            # Top 10 classes
            print(f"\n🎯 PER-CLASS METRICS (Top 10 classes by frequency):")
            
            from sklearn.metrics import classification_report
            from typing import cast
            report = cast(Dict, classification_report(
                self.y_test, y_pred,
                target_names=self.label_encoder.classes_,
                output_dict=True,
                zero_division=0
            ))
            
            # Get top classes by support
            class_metrics = []
            for cls_name, metrics in report.items():
                if cls_name not in ['accuracy', 'macro avg', 'weighted avg']:
                    if isinstance(metrics, dict) and 'support' in metrics:
                        class_metrics.append((cls_name, metrics['precision'], 
                                            metrics['recall'], metrics['f1-score'], 
                                            int(metrics['support'])))
            
            class_metrics.sort(key=lambda x: x[4], reverse=True)
            
            for cls_name, prec, rec, f1, support in class_metrics[:10]:
                print(f"   {cls_name:30s} - P:{prec:.3f} R:{rec:.3f} F1:{f1:.3f} (n={support})")
            
            # Confusion matrix summary
            cm = confusion_matrix(self.y_test, y_pred)
            correct = np.trace(cm)
            total = cm.sum()
            print(f"\n🔍 CONFUSION MATRIX")
            print(f"   Correct predictions: {correct}/{total} ({100*correct/total:.1f}%)")
    
    def save_best_model(self, output_dir: Optional[str] = None):
        """Save the best performing model
        
        Args:
            output_dir: Directory to save model
        """
        # Convert to Path object
        if output_dir is None:
            output_dir_path: Path = Path(__file__).parent.parent / "trained_models"
        else:
            output_dir_path = Path(output_dir)
        
        output_dir_path.mkdir(parents=True, exist_ok=True)
        
        # Find best model by test accuracy
        best_model_name = max(self.results.keys(), 
                             key=lambda x: self.results[x]['test_accuracy'])
        best_model = self.models[best_model_name]
        
        model_path = output_dir_path / f"ddxplus_model_{best_model_name.replace(' ', '_').lower()}.pkl"
        
        joblib.dump(best_model, model_path)
        print(f"\n💾 Best model saved: {model_path}")
        print(f"   Model: {best_model_name}")
        print(f"   Accuracy: {self.results[best_model_name]['test_accuracy']:.4f}")
        
        return best_model_name, model_path


def main():
    """Main training pipeline"""
    
    print("\n" + "="*70)
    print("🏥 TRAINING DIAGNOSTIC MODELS WITH DDxPLUS")
    print("="*70)
    print("Real Clinical Data from MILA/DDxPlus Dataset")
    
    try:
        # Initialize trainer
        trainer = DDxPlusModelTrainer()
        
        # Prepare data
        # Using training set for training, validation set for testing
        trainer.prepare_data(
            train_split="train",
            test_split="validation",
            train_limit=None,  # Use all
            test_limit=None,   # Use all
        )
        
        # Train models
        trainer.train_models()
        
        # Evaluate
        trainer.evaluate_models()
        
        # Detailed report
        trainer.print_detailed_report()
        
        # Save best model
        trainer.save_best_model()
        
        # Summary
        print("\n" + "="*70)
        print("✅ TRAINING COMPLETE")
        print("="*70)
        
        print("\n📈 Model Comparison:")
        print(f"{'Model':<25} {'Train Acc':<12} {'Test Acc':<12} {'F1-Score':<12}")
        print("-" * 61)
        for model_name, results in sorted(
            trainer.results.items(),
            key=lambda x: x[1]['test_accuracy'],
            reverse=True
        ):
            print(f"{model_name:<25} {results['train_accuracy']:<12.4f} "
                  f"{results['test_accuracy']:<12.4f} {results['f1']:<12.4f}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        trainer.db.close()


if __name__ == "__main__":
    main()
