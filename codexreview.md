# Code Review

## Findings

1. **Prediction script ignores the provided fights (High)**  
   `predict.py` rebuilds features by calling the serialized `DataPreprocessor.prepare_features()`, which always processes the original training CSV, and then attempts to locate the requested fight by index (`predict.py:47-129`). As a result, the model never scores the input file/fight you pass in—rows from the historical dataset are reused and mismatched with the supplied fighters. Load the user CSV into the preprocessor (or expose a transform method that accepts a DataFrame) and ensure rows are aligned before predicting.

2. **Holdout set reused for model selection (High)**  
   Both pipelines evaluate every model on the 2025 holdout and then call `get_best_model`, which re-evaluates each estimator on the same test set and picks a winner (`main_pipeline.py:64-75`, `model_training.py:326-348`, `improved_pipeline/main_pipeline.py:82-92`, `improved_pipeline/model_training.py:516-538`). Because the holdout results influence which model you save, the reported metrics become optimistic. Select the best candidate using validation metrics (or CV averages) and use the holdout only for the final, single evaluation.

3. **Imputation statistics are not persisted (Medium)**  
   `handle_missing_values` fills NaNs with medians computed from the training split (`data_preprocessing.py:235-254`), but those medians are not stored anywhere. At inference time, `predict.py` imputs by calling `X = X.fillna(X.median())` (`predict.py:109-112`), so medians are recomputed on whatever dataset you load—which leaks holdout statistics and produces inconsistent preprocessing. Persist the training medians (or wrap `SimpleImputer`) and reuse them for validation, testing, and inference.

4. **Draws/no-contests mislabeled as fighter 2 wins (Medium)**  
   The target is defined as `(df['winner'] == df['f_1_name']).astype(int)` (`data_preprocessing.py:63-67`, `improved_pipeline/data_preprocessing.py:80-83`). Any fight where `winner` is `Draw`, `No Contest`, or null therefore ends up labeled `0`, biasing the model toward fighter 2 and injecting noise. Filter the dataset to Win/Loss rows (or add a separate class) before training.

5. **Temporal split can silently produce empty training sets (Medium)**  
   The validation size is computed as `int(len(X_train_val) * 0.2)` and then sliced via `iloc[:-val_size]` / `iloc[-val_size:]` (`data_preprocessing.py:220-227`, `improved_pipeline/data_preprocessing.py:335-342`). With very small pre-holdout datasets this yields `val_size == 0`, so `X_train` becomes empty and downstream training crashes later with obscure errors. Guard against tiny datasets (e.g., `max(1, …)`) or raise a clear exception when you cannot form both splits.

6. **Single probability threshold reused for all models (Medium)**  
   In the improved trainer, `train_all_models` optimizes a threshold using whichever model was trained first and stores it in `self.optimal_threshold` (`improved_pipeline/model_training.py:509-512`). When `use_optimal_threshold=True`, that same cutoff is applied to every other model in `evaluate_model` (`improved_pipeline/model_training.py:422-448`), so precision/recall metrics and model selection become meaningless. Compute a threshold per model or disable the flag for estimators without their own tuned threshold.

7. **Stacking ensemble breaks temporal ordering (Medium)**  
   `create_stacking_ensemble` concatenates the train and validation splits and fits a `StackingClassifier` configured with plain `KFold` (`improved_pipeline/model_training.py:382-401`). Even with `shuffle=False`, `KFold` still trains each fold on data that include future fights relative to that fold’s validation slice, so the meta-learner is trained with leakage. Use `TimeSeriesSplit` for the meta learner or build it on a strictly earlier window.

8. **Improved config uses brittle relative path (Low)**  
   `improved_pipeline/config.py` hard-codes `DATA_PATH = '../UFC_full_data_silver.csv'` (line 6). Because every script relies on the current working directory, running `python improved_pipeline/main_pipeline.py` from the repo root tries to open a file one directory above the project (`d:\Cursor\UFC_full_data_silver.csv`) and fails. Resolve the path relative to `Path(__file__).parent` so the improved pipeline works regardless of where it is launched.

Let me know if you’d like me to patch these items or add regression tests.
