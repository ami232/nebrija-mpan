"""Genera las figuras de las slides del tema 8 (feature engineering y transformaciones).

Usa los mismos gastos médicos simulados que exercises.ipynb (semilla 42, 10 000 pacientes)
y tres conjuntos pequeños simulados para los logaritmos. Imprime los números que usan las
slides y los apuntes, para copiarlos tal cual.

    uv run python courses/nebrija-mpan/topics/08-feature-engineering/img/generar_figuras.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import PolynomialFeatures

OUT = Path(__file__).parent
ROJO, GRIS, AZUL, VERDE = "#c8102e", "#555555", "#1f4e79", "#2e7d32"
plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})


def guardar(fig, nombre):
    fig.tight_layout()
    fig.savefig(OUT / nombre, dpi=200, facecolor="white")
    plt.close(fig)


def gastos_medicos():
    """El mismo generador que exercises.ipynb."""
    np.random.seed(42)
    n = 10000
    edad = np.random.randint(0, 70, n)
    sexo = np.random.choice(["M", "F"], n)
    imc = np.clip(np.random.normal(28, 6, n), 15, 50)
    fumador = np.random.choice([0, 1], n, p=[0.8, 0.2]) & (edad > 18)
    region = np.random.choice(["Norte", "Sur"], n)
    base = 100 + edad * 50 + (edad - 20) ** 2 * 2 + np.random.uniform(size=n) * (7500 / (0.5 * edad + 1))
    g_imc = np.where(imc > 30, (imc - 30) ** 2 * 100, (imc - 20) * 50) / 10
    g_fum = np.where(fumador == 1, np.random.uniform(size=n) * edad**2.3, 0) / 2
    g_mat = np.where(
        (sexo == "F") & (edad < 46) & (edad > 16) & ((1 + np.abs(edad - 31)) * np.random.uniform(size=n) < 1),
        np.maximum(0, -1 + np.abs(np.random.normal(size=n) + 1) ** 1.5),
        0,
    ) * 2000
    g = base + g_imc + g_fum + g_mat
    g = g + np.where(region == "Norte", np.random.normal(0, 1500, n), np.random.normal(0, 1000, n))
    g = np.maximum(g, 100)
    return pd.DataFrame(
        {"edad": edad, "sexo": sexo, "imc": imc, "fumador": fumador.astype(int), "region": region, "gastos": g}
    )


df = gastos_medicos()
muestra = df.sample(1500, random_state=1)
colores = np.where(muestra["fumador"] == 1, ROJO, GRIS)
edades = np.arange(0, 70)

# --- Modelos con edad y fumador ---
m1 = smf.ols("gastos ~ edad + fumador", df).fit()
m2 = smf.ols("gastos ~ edad + I(edad**2) + fumador", df).fit()
m3 = smf.ols("gastos ~ edad + I(edad**2) + fumador + edad:fumador", df).fit()
for nombre, m in [("lineal", m1), ("cuadrático", m2), ("interacción", m3)]:
    print(f"{nombre}: R2 = {m.rsquared:.3f}, s = {np.sqrt(m.mse_resid):.0f}")
    print("   ", {k: round(v, 2) for k, v in m.params.items()})
b = m2.params
print(f"Mínimo de la parábola: edad = {-b['edad'] / (2 * b['I(edad ** 2)']):.1f}")
c = m3.params
for e in [30, 45, 60]:
    print(f"  diferencia fumador - no fumador a los {e}: {c['fumador'] + c['edad:fumador'] * e:.0f} €")


def puntos(ax):
    ax.scatter(muestra["edad"], muestra["gastos"], c=colores, alpha=0.35, s=12)
    ax.set_xlabel("Edad (años)")
    ax.set_ylabel("Gastos médicos (€)")
    ax.set_ylim(0, 16000)


def curvas(ax, m):
    for f, color, etiqueta in [(0, GRIS, "No fumador"), (1, ROJO, "Fumador")]:
        e = edades[edades > 18] if f == 1 else edades
        pred = m.predict(pd.DataFrame({"edad": e, "fumador": f}))
        ax.plot(e, pred, color=color, lw=3, label=etiqueta)
    ax.legend(loc="upper left")


# 1. Recta
fig, ax = plt.subplots(figsize=(9, 5))
puntos(ax)
curvas(ax, m1)
guardar(fig, "lineal.png")

# 2. Residuos del modelo lineal frente a la edad
res = m1.resid
fig, ax = plt.subplots(figsize=(9, 5))
ax.scatter(df.loc[muestra.index, "edad"], res[muestra.index], color=GRIS, alpha=0.3, s=12)
media = res.groupby(df["edad"] // 5 * 5 + 2.5).mean()
ax.plot(media.index, media.values, color=ROJO, lw=3, marker="o", label="Residuo medio por tramo de 5 años")
ax.axhline(0, color="black", lw=1, ls="--")
ax.set_xlabel("Edad (años)")
ax.set_ylabel("Residuo (€)")
ax.set_ylim(-6000, 9000)
ax.legend(loc="upper left")
guardar(fig, "residuos_lineal.png")

# 3. Parábola
fig, ax = plt.subplots(figsize=(9, 5))
puntos(ax)
curvas(ax, m2)
guardar(fig, "cuadratico.png")

# 4. Interacción
fig, ax = plt.subplots(figsize=(9, 5))
puntos(ax)
curvas(ax, m3)
guardar(fig, "interaccion.png")

# 5. Tramos de edad
cortes = [-1, 17, 29, 44, 59, 69]
etiquetas = ["0-17", "18-29", "30-44", "45-59", "60-69"]
df["tramo"] = pd.cut(df["edad"], bins=cortes, labels=etiquetas)
df["tramo_num"] = pd.cut(df["edad"], bins=cortes, labels=False)
m4 = smf.ols("gastos ~ C(tramo) + fumador", df).fit()
m5 = smf.ols("gastos ~ tramo_num + fumador", df).fit()
print(f"tramos como dummies: R2 = {m4.rsquared:.3f}", {k: round(v) for k, v in m4.params.items()})
print(f"tramos como número 0-4: R2 = {m5.rsquared:.3f}", {k: round(v) for k, v in m5.params.items()})
fig, ax = plt.subplots(figsize=(9, 5))
puntos(ax)
for f, color in [(0, GRIS), (1, ROJO)]:
    e = edades[edades > 18] if f == 1 else edades
    t = pd.cut(e, bins=cortes, labels=etiquetas)
    pred = m4.predict(pd.DataFrame({"tramo": t, "fumador": f}))
    ax.step(e, pred, where="mid", color=color, lw=3, label="Fumador" if f else "No fumador")
for x in cortes[1:-1]:
    ax.axvline(x + 0.5, color=GRIS, lw=0.8, ls=":")
ax.legend(loc="upper left")
guardar(fig, "tramos.png")

# 6. Sobreajuste: polinomios de grado 1 a 5 con 150 pacientes de entrenamiento
X = pd.get_dummies(df[["edad", "sexo", "imc", "fumador", "region"]], columns=["sexo", "region"], drop_first=True).astype(float)
y = df["gastos"]
filas = []
for n_train in [8000, 150]:
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, train_size=n_train, random_state=42)
    for grado in range(1, 6):
        poly = PolynomialFeatures(degree=grado, include_bias=False)
        A, B = poly.fit_transform(X_tr), poly.transform(X_te)
        m = LinearRegression().fit(A, y_tr)
        filas.append(
            {
                "n_train": n_train,
                "grado": grado,
                "columnas": A.shape[1],
                "rmse_train": np.sqrt(mean_squared_error(y_tr, m.predict(A))),
                "rmse_test": np.sqrt(mean_squared_error(y_te, m.predict(B))),
            }
        )
tabla = pd.DataFrame(filas)
print(tabla.round(0).to_string(index=False))
t = tabla[tabla["n_train"] == 150]
fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(t["grado"], t["rmse_train"], color=AZUL, lw=3, marker="o", label="Entrenamiento (150 pacientes)")
ax.plot(t["grado"], t["rmse_test"], color=ROJO, lw=3, marker="o", label="Prueba (9850 pacientes)")
ax.set_xticks(range(1, 6))
ax.set_xlabel("Grado del polinomio")
ax.set_ylabel("RMSE (€)")
ax.legend()
guardar(fig, "sobreajuste.png")

# --- Logaritmos ---
rng = np.random.default_rng(8)
# Demanda: 52 semanas, log(cantidad) = 8 - 1.5 log(precio)
precio = rng.uniform(2, 6, 52).round(2)
cantidad = np.exp(8 - 1.5 * np.log(precio) + rng.normal(0, 0.12, 52)).round()
demanda = pd.DataFrame({"precio": precio, "cantidad": cantidad})
md = smf.ols("np.log(cantidad) ~ np.log(precio)", demanda).fit()
print("log-log:", md.params.round(3).to_dict(), "R2", round(md.rsquared, 3))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
axes[0].scatter(precio, cantidad, color=GRIS, s=30)
p = np.linspace(2, 6, 100)
axes[0].plot(p, np.exp(md.params.iloc[0]) * p ** md.params.iloc[1], color=ROJO, lw=3)
axes[0].set_xlabel("Precio (€)")
axes[0].set_ylabel("Unidades vendidas")
axes[0].set_title("Escala original: una curva")
axes[1].scatter(np.log(precio), np.log(cantidad), color=GRIS, s=30)
axes[1].plot(np.log(p), md.params.iloc[0] + md.params.iloc[1] * np.log(p), color=ROJO, lw=3)
axes[1].set_xlabel("log(precio)")
axes[1].set_ylabel("log(unidades)")
axes[1].set_title("Logaritmos: una recta")
guardar(fig, "loglog.png")

# Salario: log(salario) = 9.6 + 0.08 años de formación
formacion = rng.integers(10, 21, 200)
salario = np.exp(9.6 + 0.08 * formacion + rng.normal(0, 0.2, 200)).round(-2)
ms = smf.ols("np.log(salario) ~ formacion", pd.DataFrame({"formacion": formacion, "salario": salario})).fit()
bs = ms.params["formacion"]
print(f"log-lin: {ms.params.round(4).to_dict()}, exacto {100 * (np.exp(bs) - 1):.2f} %")

# Publicidad: ventas = 50 + 20 log(publicidad)
publicidad = rng.uniform(1, 100, 60).round(1)
ventas = (50 + 20 * np.log(publicidad) + rng.normal(0, 6, 60)).round(1)
mp = smf.ols("ventas ~ np.log(publicidad)", pd.DataFrame({"publicidad": publicidad, "ventas": ventas})).fit()
bp = mp.params["np.log(publicidad)"]
print(f"lin-log: {mp.params.round(3).to_dict()}, +1 %: {bp / 100:.3f}, x2: {bp * np.log(2):.2f}")
