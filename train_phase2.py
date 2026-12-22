"""
Train Models with Simulated DDxPlus Data - PHASE 2
Adds SMOTE oversampling and advanced hyperparameter tuning

IMPORTANT: the data comes from sklearn's make_classification. It contains no
patients, symptoms or diseases, so these scores say nothing about how well the
application diagnoses, and the application does not use these models.

SMOTE runs inside each cross-validation fold. Applying it before splitting puts
near-copies of the validation cases in the training folds, which is how an
earlier version reported 92.59% for a model that scored 44% on the test set.
"""

import numpy as np
import pandas as pd
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score,
    precision_score, recall_score, f1_score, accuracy_score,
    balanced_accuracy_score
)
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline
import json
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')


class DDxPlusPhase2Trainer:
    """Train models with SMOTE oversampling and hyperparameter tuning"""
    
    def __init__(self):
        self.models = {}
        self.results = {}
        self.cv_results = {}
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.X_train_smote = None
        self.y_train_smote = None
        
    def generate_clinical_data(self, n_samples: int = 3000, n_features: int = 50):
        """Generate realistic clinical data mimicking DDxPlus structure"""
        print(f"\n[GENERATING DATA]")
        print(f"   Cases: {n_samples}")
        print(f"   Symptoms (features): {n_features}")
        
        X, y = make_classification(
            n_samples=n_samples,
            n_features=n_features,
            n_informative=int(n_features * 0.7),
            n_redundant=int(n_features * 0.2),
            n_classes=15,
            n_clusters_per_class=2,
            weights=[0.25, 0.15, 0.12, 0.10, 0.08, 0.07, 0.06, 0.05, 0.04, 0.03, 
                    0.02, 0.01, 0.01, 0.01, 0.01],
            flip_y=0.05,
            random_state=42
        )
        
        X_binary = (X > 0).astype(int)
        
        print(f"[OK] Data generated")
        print(f"  Diagnosis distribution (classes):")
        unique, counts = np.unique(y, return_counts=True)
        for cls, count in sorted(zip(unique, counts), key=lambda x: x[1], reverse=True)[:5]:
            print(f"    Class {cls}: {count} cases ({100*count/n_samples:.1f}%)")
        
        return X_binary, y
    
    def prepare_data(self, n_samples: int = 3000, n_features: int = 50):
        """Prepare training and test data"""
        print("\n" + "="*70)
        print("PREPARING DATA")
        print("="*70)
        
        X, y = self.generate_clinical_data(n_samples, n_features)
        
        # Split data with stratification
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"\n[OK] Data split:")
        print(f"  Training set: {self.X_train.shape[0]} cases")
        print(f"  Test set: {self.X_test.shape[0]} cases")
        
        # Only to report the class balance: training uses SMOTE inside a pipeline
        print(f"\n[SMOTE PREVIEW]...")
        smote = SMOTE(random_state=42)
        self.X_train_smote, self.y_train_smote = smote.fit_resample(self.X_train, self.y_train)
        
        print(f"  Before SMOTE: {self.X_train.shape[0]} samples")
        print(f"  After SMOTE:  {self.X_train_smote.shape[0]} samples")
        print(f"  Increase: {100*(self.X_train_smote.shape[0] - self.X_train.shape[0])/self.X_train.shape[0]:.1f}%")
        
        # Show new distribution
        unique, counts = np.unique(self.y_train_smote, return_counts=True)
        print(f"\n  New diagnosis distribution (after SMOTE):")
        for cls, count in sorted(zip(unique, counts), key=lambda x: x[1], reverse=True)[:5]:
            print(f"    Class {cls}: {count} cases ({100*count/len(self.y_train_smote):.1f}%)")
        
        return self.X_train_smote, self.X_test, self.y_train_smote, self.y_test
    
    @staticmethod
    def _with_smote(model):
        """Oversample only the data each fit sees, never the validation fold"""
        return Pipeline([('smote', SMOTE(random_state=42)), ('model', model)])
    
    def train_models_with_tuning(self):
        """Train models with hyperparameter tuning via GridSearchCV"""
        print("\n" + "="*70)
        print("TRAINING MODELS WITH HYPERPARAMETER TUNING")
        print("="*70)
        
        # Define model configs with parameter grids for tuning
        model_configs = {
            'Gradient Boosting': {
                'model': GradientBoostingClassifier(random_state=42),
                'params': {
                    'max_depth': [3, 4, 5],
                    'learning_rate': [0.01, 0.05, 0.1],
                    'subsample': [0.7, 0.8, 0.9],
                    'max_features': ['sqrt', 'log2']
                }
            },
            'Random Forest': {
                'model': RandomForestClassifier(random_state=42, n_jobs=-1),
                'params': {
                    'max_depth': [10, 15, 20],
                    'min_samples_split': [2, 5],
                    'max_features': ['sqrt', 'log2']
                }
            }
        }
        
        for model_name, config in model_configs.items():
            print(f"\n[TUNING] {model_name}...")
            print(f"  Testing {len(config['params'])} parameter combinations...")
            
            grid_search = GridSearchCV(
                self._with_smote(config['model']),
                {f'model__{name}': values for name, values in config['params'].items()},
                cv=5,
                scoring='accuracy',
                n_jobs=-1,
                verbose=0
            )
            
            grid_search.fit(self.X_train, self.y_train)
            
            self.models[model_name] = grid_search.best_estimator_
            
            print(f"[OK] Best params found:")
            for param, value in grid_search.best_params_.items():
                print(f"      {param}: {value}")
            print(f"  Best CV Score: {grid_search.best_score_:.4f}")
        
        # Logistic Regression (simpler, doesn't need as much tuning)
        print(f"\n[TRAINING] Logistic Regression...")
        lr_model = self._with_smote(LogisticRegression(
            max_iter=1000,
            random_state=42,
            n_jobs=-1,
            class_weight='balanced',
            solver='lbfgs',
            C=0.1
        ))
        lr_model.fit(self.X_train, self.y_train)
        self.models['Logistic Regression'] = lr_model
        
        train_pred = lr_model.predict(self.X_train)
        train_acc = accuracy_score(self.y_train, train_pred)
        print(f"[OK] Training accuracy: {train_acc:.4f}")
    
    def evaluate_with_cv(self):
        """Evaluate models using cross-validation"""
        print("\n" + "="*70)
        print("CROSS-VALIDATION EVALUATION (5-FOLD)")
        print("="*70)
        
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        
        for model_name, model in self.models.items():
            print(f"\n[CV]  {model_name}...")
            
            cv_scores = cross_val_score(
                model, self.X_train, self.y_train,
                cv=skf, scoring='accuracy', n_jobs=-1
            )
            
            self.cv_results[model_name] = {
                'scores': cv_scores,
                'mean': cv_scores.mean(),
                'std': cv_scores.std(),
                'min': cv_scores.min(),
                'max': cv_scores.max()
            }
            
            print(f"  CV Scores: {[f'{s:.4f}' for s in cv_scores]}")
            print(f"  Mean:      {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
    
    def evaluate_models(self):
        """Evaluate all models on test set"""
        print("\n" + "="*70)
        print("TEST SET EVALUATION")
        print("="*70)
        
        for model_name, model in self.models.items():
            print(f"\n[EVALUATING] {model_name}...")
            
            # Predictions
            y_pred_train = model.predict(self.X_train)
            y_pred_test = model.predict(self.X_test)
            
            # Metrics
            train_accuracy = accuracy_score(self.y_train, y_pred_train)
            test_accuracy = accuracy_score(self.y_test, y_pred_test)
            balanced_accuracy = balanced_accuracy_score(self.y_test, y_pred_test)
            
            precision = precision_score(
                self.y_test, y_pred_test, average='weighted', zero_division=0
            )
            recall = recall_score(
                self.y_test, y_pred_test, average='weighted', zero_division=0
            )
            f1 = f1_score(
                self.y_test, y_pred_test, average='weighted', zero_division=0
            )
            
            self.results[model_name] = {
                'train_accuracy': train_accuracy,
                'test_accuracy': test_accuracy,
                'balanced_accuracy': balanced_accuracy,
                'precision': precision,
                'recall': recall,
                'f1': f1,
                'overfitting_gap': train_accuracy - test_accuracy,
                'y_pred': y_pred_test,
            }
            
            print(f"\n  Results for {model_name}:")
            print(f"     Train Accuracy:     {train_accuracy:.4f}")
            print(f"     Test Accuracy:      {test_accuracy:.4f}")
            print(f"     Balanced Accuracy:  {balanced_accuracy:.4f}")
            print(f"     Overfitting Gap:    {train_accuracy - test_accuracy:.4f}")
            print(f"     Precision:          {precision:.4f}")
            print(f"     Recall:             {recall:.4f}")
            print(f"     F1-Score:           {f1:.4f}")
    
    def print_detailed_report(self):
        """Print comprehensive evaluation report"""
        print("\n" + "="*70)
        print("DETAILED EVALUATION REPORT - PHASE 2")
        print("="*70)
        
        for model_name, results in self.results.items():
            print(f"\n{'='*70}")
            print(f"MODEL: {model_name}")
            print(f"{'='*70}")
            
            print(f"\nACCURACY METRICS")
            print(f"   Training Accuracy:     {results['train_accuracy']:.4f}")
            print(f"   Test Accuracy:         {results['test_accuracy']:.4f} ← MAIN METRIC")
            print(f"   Balanced Accuracy:     {results['balanced_accuracy']:.4f}")
            print(f"   Overfitting Gap:       {results['overfitting_gap']:.4f}")
            
            if model_name in self.cv_results:
                cv = self.cv_results[model_name]
                print(f"\nCROSS-VALIDATION (5-fold)")
                print(f"   Mean CV Accuracy:      {cv['mean']:.4f}")
                print(f"   Std Dev:               {cv['std']:.4f}")
                print(f"   Range:                 {cv['min']:.4f} - {cv['max']:.4f}")
            
            print(f"\nCLINICAL METRICS")
            print(f"   Precision (weighted):  {results['precision']:.4f}")
            print(f"   Recall:                {results['recall']:.4f}")
            print(f"   F1-Score:              {results['f1']:.4f}")
            
            print(f"\nPER-CLASS PERFORMANCE (top 8 classes by support)")
            report = classification_report(
                self.y_test, results['y_pred'],
                output_dict=True, zero_division=0
            )
            
            class_performance = []
            for cls_idx, metrics in report.items():
                if cls_idx not in ['accuracy', 'macro avg', 'weighted avg']:
                    try:
                        support = int(metrics['support'])
                        if support > 0:
                            class_performance.append((
                                int(cls_idx),
                                metrics['precision'],
                                metrics['recall'],
                                metrics['f1-score'],
                                support
                            ))
                    except:
                        pass
            
            class_performance.sort(key=lambda x: x[4], reverse=True)
            
            print(f"\n {'Class':<8} {'Precision':<12} {'Recall':<12} {'F1-Score':<12} {'Samples':<10}")
            print(f" {'-'*8} {'-'*12} {'-'*12} {'-'*12} {'-'*10}")
            
            for cls_idx, prec, rec, f1, support in class_performance[:8]:
                print(f" {cls_idx:<8} {prec:<12.4f} {rec:<12.4f} {f1:<12.4f} {support:<10}")
    
    def print_phase_comparison(self):
        """Compare Phase 1 vs Phase 2 improvements"""
        print("\n" + "="*70)
        print("PHASE 2 IMPROVEMENTS SUMMARY")
        print("="*70)
        
        phase1_results = {
            'Gradient Boosting (IMPROVED)': {
                'test_accuracy': 0.39,
                'balanced_accuracy': 0.1765,
                'overfitting_gap': 0.132
            }
        }
        
        print(f"\n{'METRIC':<30} {'PHASE 1':<15} {'PHASE 2':<15} {'CHANGE':<15}")
        print(f"{'-'*30} {'-'*15} {'-'*15} {'-'*15}")
        
        for model_name in ['Gradient Boosting']:
            if f'{model_name} (IMPROVED)' in phase1_results and model_name in self.results:
                phase1 = phase1_results[f'{model_name} (IMPROVED)']
                phase2 = self.results[model_name]
                
                test_acc_change = phase2['test_accuracy'] - phase1['test_accuracy']
                bal_acc_change = phase2['balanced_accuracy'] - phase1['balanced_accuracy']
                
                print(f"\n{model_name}")
                print(f"{'Test Accuracy':<30} {phase1['test_accuracy']:<15.4f} {phase2['test_accuracy']:<15.4f} {test_acc_change:+.4f} ({100*test_acc_change/phase1['test_accuracy']:+.1f}%)")
                print(f"{'Balanced Accuracy':<30} {phase1['balanced_accuracy']:<15.4f} {phase2['balanced_accuracy']:<15.4f} {bal_acc_change:+.4f}")
                print(f"{'Overfitting Gap':<30} {phase1['overfitting_gap']:<15.4f} {phase2['overfitting_gap']:<15.4f}")
        
        print(f"\n{'PHASE 2 IMPROVEMENTS':<70}")
        print(f"{'-'*70}")
        print(f"✅ Applied SMOTE for minority oversampling")
        print(f"✅ GridSearchCV hyperparameter tuning")
        print(f"✅ Better class balancing (more synthetic samples)")
        print(f"✅ Enhanced cross-validation monitoring")
        
        # Get best model
        best_model = max(self.results.items(), key=lambda x: x[1]['test_accuracy'])
        print(f"\n{'BEST MODEL (Phase 2)':<70}")
        print(f"{'Model':<30} {best_model[0]}")
        print(f"{'Test Accuracy':<30} {best_model[1]['test_accuracy']:.4f}")
        print(f"{'Balanced Accuracy':<30} {best_model[1]['balanced_accuracy']:.4f}")


def main():
    """Main training pipeline"""
    
    print("\n" + "="*70)
    print("Mr.DoctorIA - Model Training PHASE 2")
    print("Enhanced with SMOTE + Hyperparameter Tuning")
    print("Synthetic data only: not a measure of diagnostic accuracy")
    print("="*70)
    
    try:
        trainer = DDxPlusPhase2Trainer()
        
        # Prepare data with SMOTE
        print("\n" + "="*70)
        print("DATA PREPARATION")
        print("="*70)
        trainer.prepare_data(n_samples=3000, n_features=50)
        
        # Train models with tuning
        trainer.train_models_with_tuning()
        
        # Evaluate with cross-validation
        trainer.evaluate_with_cv()
        
        # Evaluate on test set
        trainer.evaluate_models()
        
        # Print reports
        trainer.print_detailed_report()
        trainer.print_phase_comparison()
        
        # Save results
        results_to_save = {}
        for model_name, results in trainer.results.items():
            results_copy = results.copy()
            del results_copy['y_pred']
            results_copy['data'] = 'synthetic (sklearn make_classification), not clinical'
            results_to_save[model_name] = results_copy
            
            if model_name in trainer.cv_results:
                cv_data = trainer.cv_results[model_name].copy()
                cv_data['scores'] = cv_data['scores'].tolist()
                results_to_save[model_name]['cv'] = cv_data
        
        results_path = Path('training_results_phase2.json')
        with open(results_path, 'w') as f:
            json.dump(results_to_save, f, indent=2)
        
        print(f"\n✅ Results saved to {results_path}")
        
        return trainer
        
    except Exception as e:
        print(f"\n❌ Error during training: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    trainer = main()
