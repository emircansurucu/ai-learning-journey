"""Ders 22: ayrılmış veride ölçekleme, model seçimi ve son değerlendirme.

Çalıştırma: python 22-sensor-uygulamasi.py
Bağımlılıklar: numpy, scikit-learn, matplotlib
Ölçümler ../data/22-sensor.csv dosyasından okunur.
Çıktılar ../assets ve ../results içine kaydedilir.
"""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def scores(y, prediction):
    residual = prediction - y
    return {
        "MAE_kPa": float(np.mean(np.abs(residual))),
        "MSE_kPa2": float(np.mean(residual ** 2)),
        "RMSE_kPa": float(np.sqrt(np.mean(residual ** 2))),
    }


def main():
    chapter = Path(__file__).resolve().parents[1]
    data = np.genfromtxt(chapter / "data/22-sensor.csv", delimiter=",",
                         names=True, dtype=None, encoding="utf-8")
    X = np.column_stack([data["voltage_V"], data["temperature_delta_C"]])
    y = data["pressure_kPa"]
    train, val, test = [data["split"] == part
                        for part in ["train", "validation", "test"]]
    X_train, y_train = X[train], y[train]
    X_val, y_val = X[val], y[val]
    n = len(y_train)

    # Adaylar ve seçim ölçütü test değerlendirmesinden önce belirlenir.
    candidates = [
        ("Sabit ortalama", DummyRegressor(strategy="mean")),
        ("En küçük kareler", make_pipeline(StandardScaler(), LinearRegression())),
        ("Ridge λ=0.01", make_pipeline(StandardScaler(), Ridge(alpha=n * 0.01))),
        ("Ridge λ=0.1", make_pipeline(StandardScaler(), Ridge(alpha=n * 0.1))),
        ("Ridge λ=1", make_pipeline(StandardScaler(), Ridge(alpha=n * 1.0))),
        ("Lasso λ=0.1", make_pipeline(StandardScaler(),
                                    Lasso(alpha=0.1, max_iter=10000, tol=1e-10))),
    ]
    rows = []
    fitted = {}
    for name, model in candidates:
        # Pipeline, ortalama ve ölçekleri yalnızca eğitimden öğrenir.
        model.fit(X_train, y_train)
        rows.append({"model": name,
                     "train": scores(y_train, model.predict(X_train)),
                     "validation": scores(y_val, model.predict(X_val))})
        fitted[name] = model
    # Eşit sonuçta aday listesindeki ilk model seçilir.
    chosen = min(rows, key=lambda row: row["validation"]["MSE_kPa2"])
    selected = fitted[chosen["model"]]

    # Bu uygulamada yeniden eğitim yapılmaz; seçilen model sabitlenir.
    # Test yalnızca seçilmiş model ve önceden belirlenmiş baseline için açılır.
    X_test, y_test = X[test], y[test]
    test_prediction = selected.predict(X_test)
    baseline_prediction = fitted["Sabit ortalama"].predict(X_test)
    result = {
        "counts": {"train": int(train.sum()), "validation": int(val.sum()),
                   "test": int(test.sum())},
        "selection_metric": "validation MSE_kPa2",
        "candidates": rows,
        "selected_model": chosen["model"],
        "refit_on_train_plus_validation": False,
        "test_selected": scores(y_test, test_prediction),
        "test_baseline": scores(y_test, baseline_prediction),
        "test_rows": [{"voltage_V": float(x[0]), "temperature_delta_C": float(x[1]),
                       "target_kPa": float(target), "prediction_kPa": float(pred)}
                      for x, target, pred in zip(X_test, y_test, test_prediction)],
        "new_input": {"voltage_V": 2.0, "temperature_delta_C": 10.0,
                      "prediction_kPa": float(selected.predict([[2.0, 10.0]])[0])},
    }
    if chosen["model"] != "Sabit ortalama":
        scaler, estimator = selected[0], selected[-1]
        w = estimator.coef_ / scaler.scale_
        b = float(estimator.intercept_ - w @ scaler.mean_)
        result["selected_parameters"] = {
            "training_mean": scaler.mean_.tolist(),
            "training_scale": scaler.scale_.tolist(),
            "scaled_coefficients": estimator.coef_.tolist(),
            "scaled_intercept": float(estimator.intercept_),
            "raw_coefficients": w.tolist(), "raw_intercept": b,
        }
        # Ham denklem ile bütün Pipeline tahminleri aynı olmalı.
        np.testing.assert_allclose(X_test @ w + b, test_prediction)

    assets, results = chapter / "assets", chapter / "results"
    assets.mkdir(exist_ok=True); results.mkdir(exist_ok=True)
    (results / "22-sonuclar.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "svg.fonttype": "none", "axes.spines.top": False,
                         "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(10, 4.8), layout="constrained")
    positions = np.arange(len(rows))
    ax.bar(positions - .18, [r["train"]["MSE_kPa2"] for r in rows],
           width=.36, label="Eğitim", color="#2563eb")
    ax.bar(positions + .18, [r["validation"]["MSE_kPa2"] for r in rows],
           width=.36, label="Doğrulama", color="#16a34a")
    ax.set(xticks=positions, xticklabels=[r["model"] for r in rows],
           ylabel="MSE (kPa²)", yscale="log",
           title="Model seçimi: yalnızca eğitim ve doğrulama sonuçları")
    ax.tick_params(axis="x", labelrotation=15); ax.grid(axis="y", alpha=.2)
    ax.legend(); fig.savefig(assets / "22-aday-karsilastirma.svg")
    fig.savefig(assets / "22-aday-karsilastirma.png", dpi=140)
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(10, 4.5), layout="constrained")
    lower = min(y_test.min(), test_prediction.min()) - 2
    upper = max(y_test.max(), test_prediction.max()) + 2
    axs[0].plot([lower, upper], [lower, upper], color="#94a3b8", ls="--",
                label="Tahmin = hedef")
    axs[0].scatter(y_test, test_prediction, color="#2563eb", s=55)
    axs[0].set(xlabel="Referans hedef (kPa)", ylabel="Tahmin (kPa)",
               title="Seçilen model: sekiz test örneği", xlim=(lower, upper),
               ylim=(lower, upper)); axs[0].set_aspect("equal"); axs[0].legend()
    axs[1].axhline(0, color="#94a3b8", ls="--")
    axs[1].scatter(test_prediction, test_prediction - y_test,
                   color="#f97316", s=55)
    axs[1].set(xlabel="Tahmin (kPa)", ylabel="Tahmin − hedef (kPa)",
               title="Test artıkları: yapı veya büyük sapma var mı?")
    for ax in axs: ax.grid(alpha=.15)
    fig.savefig(assets / "22-test-tahminleri.svg")
    fig.savefig(assets / "22-test-tahminleri.png", dpi=140); plt.close(fig)
    for row in rows:
        print(f"{row['model']}: train MSE={row['train']['MSE_kPa2']:.6f}, "
              f"validation MSE={row['validation']['MSE_kPa2']:.6f}")
    print("Seçilen:", result["selected_model"])
    print("Test:", result["test_selected"])
    print("Baseline test:", result["test_baseline"])
    print("Yeni giriş:", result["new_input"])


if __name__ == "__main__":
    main()
