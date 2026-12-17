
from pathlib import Path

import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import GroupShuffleSplit
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# File paths
base = Path(__file__).resolve().parent
raw = base / "Data lake" / "raw"
curated = base / "Data lake" / "curated"
results = base / "results"

curated.mkdir(exist_ok=True)
results.mkdir(exist_ok=True)

# Load datasets
places = pd.read_csv(
    raw / "cdc_places_2025.csv",
    dtype={"CountyFIPS": str}
)

svi = pd.read_csv(
    raw / "cdc_svi_2022.csv",
    dtype={"FIPS": str}
)

target = "DIABETES_AdjPrev"

places_features = [
    "OBESITY_AdjPrev",
    "CSMOKING_AdjPrev",
    "LPA_AdjPrev",
    "SLEEP_AdjPrev"
]

svi_features = [
    "EP_POV150",
    "EP_UNEMP",
    "EP_UNINSUR"
]

features = places_features + svi_features

# Select relevant columns
places = places[
    ["CountyFIPS", "StateAbbr", target]
    + places_features
].copy()

svi = svi[
    ["FIPS"] + svi_features
].copy()

# Standardize geographic identifiers
places["CountyFIPS"] = places["CountyFIPS"].str.zfill(5)
svi["FIPS"] = svi["FIPS"].str.zfill(5)

# Join datasets
data = places.merge(
    svi,
    left_on="CountyFIPS",
    right_on="FIPS",
    how="inner",
    validate="one_to_one"
)

data = data.drop(columns=["FIPS"])

print("Num of matched records:", len(data))

# Clean numerical values
for col in features + [target]:
    data[col] = pd.to_numeric(
        data[col], errors="coerce"
    )

    data.loc[
        (data[col] < 0) | (data[col] > 100),
        col
    ] = np.nan

data = data.dropna(
    subset=features + [target]
).reset_index(drop=True)

print("Num of valid records:", len(data))

data.to_csv(
    curated / "county_health_data.csv",
    index=False
)

# Separate training and testing states
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

train_idx, test_idx = next(
    splitter.split(data, groups=data["StateAbbr"])
)

train = data.iloc[train_idx]
test = data.iloc[test_idx]

X_train = train[features]
X_test = test[features]

y_train = train[target]
y_test = test[target]

print("Num of training records:", len(train))
print("Num of testing records:", len(test))

print(
    "Testing states:",
    sorted(test["StateAbbr"].unique())
)

# Define models
models = {
    "Linear Regression": LinearRegression(),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        min_samples_leaf=5,
        n_jobs=-1
    )
}

metrics = []

predictions = test[
    ["CountyFIPS", "StateAbbr", target]
].copy()

# Train and evaluate models
for name, model in models.items():
    model.fit(X_train, y_train)

    predicted = model.predict(X_test)

    mae = mean_absolute_error(
        y_test, predicted
    )

    rmse = np.sqrt(
        mean_squared_error(y_test, predicted)
    )

    r2 = r2_score(y_test, predicted)

    metrics.append({
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    })

    predictions[name] = predicted

    print("\n" + name)
    print(f"MAE: {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R2: {r2:.4f}")

    filename = name.lower().replace(" ", "_")

    joblib.dump(
        model,
        results / f"{filename}.joblib"
    )

# Save evaluation results
pd.DataFrame(metrics).to_csv(
    results / "model_metrics.csv",
    index=False
)

predictions.to_csv(
    results / "model_predictions.csv",
    index=False
)

# Actual vs predicted plot
plt.figure(figsize=(7, 6))

for name in models:
    plt.scatter(
        y_test,
        predictions[name],
        alpha=0.45,
        label=name
    )

low = min(
    y_test.min(),
    predictions[list(models)].min().min()
)

high = max(
    y_test.max(),
    predictions[list(models)].max().max()
)

plt.plot(
    [low, high],
    [low, high],
    linestyle="--"
)

plt.xlabel("Actual diabetes prevalence (%)")
plt.ylabel("Predicted diabetes prevalence (%)")
plt.title("Actual vs. Predicted Diabetes Prevalence")
plt.legend()
plt.tight_layout()

plt.savefig(
    results / "actual_vs_predicted.png",
    dpi=300
)

plt.close()

# Random forest feature importance
importance = pd.Series(
    models["Random Forest"].feature_importances_,
    index=features
).sort_values()

importance.to_csv(
    results / "feature_importance.csv",
    header=["Importance"]
)

plt.figure(figsize=(8, 5))
importance.plot(kind="barh")

plt.xlabel("Feature importance")
plt.title("Random Forest Feature Importance")
plt.tight_layout()

plt.savefig(
    results / "feature_importance.png",
    dpi=300
)

plt.close()

print("\nModel training completed.")
print("Results saved in:", results)
