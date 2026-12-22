# Clinical Validation Framework

## Clinical Metrics Definition

### Sensitivity (True Positive Rate)
$$\text{Sensitivity} = \frac{TP}{TP + FN}$$

Measures the ability to correctly identify positive cases. **Critical for screening tests.**

**Minimum acceptable**: 95% (catch most positive cases)

### Specificity (True Negative Rate)
$$\text{Specificity} = \frac{TN}{TN + FP}$$

Measures the ability to correctly identify negative cases. **Critical for confirmatory tests.**

**Minimum acceptable**: 95% (minimize false positives)

### Positive Predictive Value (PPV)
$$\text{PPV} = \frac{TP}{TP + FP}$$

Probability that a positive result is truly positive.

### Negative Predictive Value (NPV)
$$\text{NPV} = \frac{TN}{TN + FN}$$

Probability that a negative result is truly negative.

### AUC-ROC
Area Under the Receiver Operating Characteristic Curve

**Range**: 0.5 (random) to 1.0 (perfect)  
**Acceptable**: ≥ 0.85

---

## Current Status: Not Clinically Validated

- **The application uses symptom rules, not a trained model** (`backend/app/services/triage.py`).
  Alarm signs are checked first; a condition is suggested only when at least two symptoms support it.
- **No accuracy, sensitivity or specificity has been measured on patients.** The API returns
  `confidence: null` for that reason.
- The alarm signs follow public guidance (sources in `triage.py`) but **have not been reviewed by a
  clinician**. They are keyword rules: an alarm sign described in an unforeseen way can be missed.

### Why the earlier 92.59% was wrong

`training_results_phase2.json` comes from `make_classification`, a generator of random numbers: its 15
classes are not diseases. The 92.59% was also a cross-validation score computed after SMOTE had put
near-copies of the validation cases in the training folds. The same model scored 44% on the test set.
With SMOTE inside each fold, cross-validation falls to the level of the test set (always answering the most common class gives 24%):

| Model (synthetic data) | Cross-validation | Test | Balanced test |
|---|---|---|---|
| Gradient Boosting | 41.5% | 47.8% | 25.1% |
| Random Forest | 39.7% | 40.8% | 20.9% |
| Logistic Regression | 26.3% | 26.8% | 16.0% |

These scores describe random numbers. They must not be quoted as diagnostic accuracy.

---

## Model Validation Protocol

### Phase 1: Development Validation
- [ ] Train model on labeled data
- [ ] Calculate metrics on held-out test set
- [ ] Analyze performance on demographic subgroups
- [ ] Document all assumptions and limitations

### Phase 2: Clinical Review
- [ ] Present results to clinical team
- [ ] Validate findings with expert clinicians
- [ ] Review edge cases and failure modes
- [ ] Identify clinical constraints

### Phase 3: Prospective Validation
- [ ] Test model on new, unseen patient data
- [ ] Monitor for model drift
- [ ] Compare predictions with clinical diagnoses
- [ ] Assess adoption and workflow integration

### Phase 4: Continuous Monitoring
- [ ] Track performance metrics in production
- [ ] Alert on performance degradation
- [ ] Retrain models quarterly
- [ ] Maintain audit trail of all changes

---

## HIPAA Compliance in ML Context

### Data Privacy
- ✅ De-identify all training data
- ✅ No names, SSNs, or medical record numbers stored
- ✅ Use synthetic data when possible
- ✅ Implement proper access controls

### Model Interpretability
- ✅ Provide explanation for each prediction
- ✅ Show most influential features
- ✅ Enable clinician override of recommendations
- ✅ Document model limitations

### Audit Trail
- ✅ Log all predictions made
- ✅ Record clinician validation/override
- ✅ Track model version used
- ✅ Maintain immutable audit logs

---

## Risk Assessment

### High-Risk Predictions
- Sensitivity > 95%
- Specificity > 95%
- AUC-ROC > 0.90
- **Action**: Automatic flagging for clinician review

### Medium-Risk Predictions
- Sensitivity 90-95%
- Specificity 90-95%
- AUC-ROC 0.85-0.90
- **Action**: Require clinician confirmation

### Low-Risk Predictions
- Sensitivity < 90%
- Specificity < 90%
- AUC-ROC < 0.85
- **Action**: Use as reference only, never for diagnosis

---

## Clinical Use Cases

### Use Case 1: Diabetes Screening
- **Algorithm**: Classification (Binary: Diabetes / No Diabetes)
- **Minimum Sensitivity**: 95%
- **Minimum Specificity**: 90%
- **Validation**: Compare with HbA1c results
- **Clinical Impact**: Early identification for intervention

### Use Case 2: Hypertension Detection
- **Algorithm**: Classification (Binary)
- **Minimum Sensitivity**: 95%
- **Minimum Specificity**: 90%
- **Validation**: Compare with clinical BP monitoring
- **Clinical Impact**: Prevent cardiovascular complications

---

## Documentation Requirements

For each model in production:
- [ ] Training data description and size
- [ ] Feature definitions and units
- [ ] Model architecture and hyperparameters
- [ ] Validation metrics and curves
- [ ] Known limitations and edge cases
- [ ] Clinical review sign-off
- [ ] Intended use and user instructions

---

**Framework Version**: 1.0  
**Last Updated**: March 2026
