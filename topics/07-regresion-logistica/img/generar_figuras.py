"""Genera las figuras de las slides del tema 7 (regresión logística).

Datos simulados de churn: la probabilidad de abandono baja con la antigüedad del cliente.
Imprime los números que usan las slides (recta de mínimos cuadrados, predicciones,
coeficientes de la logística), para copiarlos tal cual.

    uv run python courses/nebrija-mpan/topics/07-regresion-logistica/img/generar_figuras.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import statsmodels.api as sm

OUT = Path(__file__).parent
ROJO, GRIS, AZUL, VERDE = "#c8102e", "#555555", "#1f4e79", "#2e7d32"
plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})


def guardar(fig, nombre):
    fig.tight_layout()
    fig.savefig(OUT / nombre, dpi=200, facecolor="white")
    plt.close(fig)


# Datos: 120 clientes, antigüedad de 1 a 60 meses, P(churn) = sigmoide(4 - 0.15 * meses)
rng = np.random.default_rng(7)
meses = rng.uniform(1, 60, 120).round()
p_real = 1 / (1 + np.exp(-(4 - 0.15 * meses)))
churn = rng.binomial(1, p_real)

lineal = sm.OLS(churn, sm.add_constant(meses)).fit()
logit = sm.Logit(churn, sm.add_constant(meses)).fit(disp=0)
b0, b1 = lineal.params
c0, c1 = logit.params
print(f"Clientes: {len(meses)}, abandonan: {churn.sum()}")
print(f"Recta: y = {b0:.3f} + ({b1:.4f}) * meses")
print(f"Logística: z = {c0:.3f} + ({c1:.4f}) * meses")
for m in [1, 6, 12, 24, 48, 60]:
    print(f"  {m:>2} meses: lineal {b0 + b1 * m:.2f}, logística {1 / (1 + np.exp(-(c0 + c1 * m))):.2f}")

x = np.linspace(-5, 70, 300)
jitter = rng.uniform(-0.03, 0.03, len(meses))

# 1. El problema: la recta se sale de [0, 1]
fig, ax = plt.subplots(figsize=(9, 5))
ax.scatter(meses, churn + jitter, c=np.where(churn == 1, ROJO, GRIS), alpha=0.6, s=35)
y = b0 + b1 * x
ax.plot(x, y, color=AZUL, lw=2.5, label="Recta de regresión lineal")
ax.fill_between(x, y, 1, where=y > 1, color=ROJO, alpha=0.15)
ax.fill_between(x, y, 0, where=y < 0, color=ROJO, alpha=0.15)
ax.axhline(0, color=GRIS, ls="--", lw=1)
ax.axhline(1, color=GRIS, ls="--", lw=1)
ax.set_xlabel("Antigüedad del cliente (meses)")
ax.set_ylabel("Abandona (1) / no abandona (0)")
ax.set_ylim(-0.45, 1.35)
ax.set_xlim(-5, 70)
ax.legend(loc="upper right", frameon=False)
guardar(fig, "recta_churn.png")

# 2. La sigmoide
fig, ax = plt.subplots(figsize=(8, 4.5))
z = np.linspace(-6, 6, 300)
ax.plot(z, 1 / (1 + np.exp(-z)), color=ROJO, lw=3)
ax.axhline(0.5, color=GRIS, ls=":", lw=1)
ax.axvline(0, color=GRIS, ls=":", lw=1)
ax.axhline(0, color=GRIS, ls="--", lw=1)
ax.axhline(1, color=GRIS, ls="--", lw=1)
ax.set_xlabel("$z$")
ax.set_ylabel(r"$\sigma(z)$")
ax.set_yticks([0, 0.5, 1])
guardar(fig, "sigmoide.png")

# 3. La logística ajustada a los mismos datos
fig, ax = plt.subplots(figsize=(9, 5))
ax.scatter(meses, churn + jitter, c=np.where(churn == 1, ROJO, GRIS), alpha=0.6, s=35)
ax.plot(x, b0 + b1 * x, color=AZUL, lw=1.5, ls="--", label="Recta de regresión lineal")
ax.plot(x, 1 / (1 + np.exp(-(c0 + c1 * x))), color=ROJO, lw=3, label="Regresión logística")
ax.axhline(0, color=GRIS, ls="--", lw=1)
ax.axhline(1, color=GRIS, ls="--", lw=1)
ax.set_xlabel("Antigüedad del cliente (meses)")
ax.set_ylabel("P(abandona)")
ax.set_ylim(-0.45, 1.35)
ax.set_xlim(-5, 70)
ax.legend(loc="upper right", frameon=False)
guardar(fig, "logistica_churn.png")

# 4. Log-loss según la probabilidad predicha
fig, ax = plt.subplots(figsize=(8, 4.5))
p = np.linspace(0.005, 0.995, 300)
ax.plot(p, -np.log(p), color=ROJO, lw=3, label="Abandona ($y = 1$): $-\\log(\\hat{p})$")
ax.plot(p, -np.log(1 - p), color=GRIS, lw=3, label="No abandona ($y = 0$): $-\\log(1 - \\hat{p})$")
ax.set_xlabel("Probabilidad de abandono predicha $\\hat{p}$")
ax.set_ylabel("Pérdida")
ax.set_ylim(0, 5)
ax.legend(frameon=False, loc="upper center")
guardar(fig, "log_loss.png")

# 5. Curvas ROC de tres modelos
fig, ax = plt.subplots(figsize=(5.5, 5.5))
for nombre, sep, color in [("Bueno (AUC 0.92)", 2.0, ROJO), ("Regular (AUC 0.76)", 1.0, AZUL)]:
    neg = rng.normal(0, 1, 5000)
    pos = rng.normal(sep, 1, 5000)
    umbrales = np.linspace(-5, 7, 400)
    tpr = [(pos >= t).mean() for t in umbrales]
    fpr = [(neg >= t).mean() for t in umbrales]
    auc = (pos[:, None] > neg[None, :2000]).mean()
    print(f"ROC {nombre}: AUC simulada {auc:.2f}")
    ax.plot(fpr, tpr, color=color, lw=2.5, label=nombre)
ax.plot([0, 1], [0, 1], color=GRIS, ls="--", lw=1.5, label="Aleatorio (AUC 0.5)")
ax.set_xlabel("Tasa de falsos positivos (FPR)")
ax.set_ylabel("Tasa de verdaderos positivos (TPR)")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.01)
ax.legend(frameon=False, loc="lower right", fontsize=11)
guardar(fig, "roc.png")
