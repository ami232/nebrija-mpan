# 8.4 Tramos

> Versión web, con demos interactivas: <https://alberpro.com/nebrija-mpan/topics/08-feature-engineering/tramos/>

**Antes de empezar:** esta página usa las [variables indicadoras (*dummies*)](../06-regresion-lineal-multiple/modelo.md#predictores-categóricos-variables-indicadoras) y el caso de los gastos médicos de [por qué crear variables nuevas](variables-nuevas.md). Conviene haber leído [polinomios e interacciones](polinomios-interacciones.md), porque aquí se compara con el modelo cuadrático.

## Una tabla de primas por edades

Las aseguradoras no suelen publicar una fórmula con la edad al cuadrado. Publican una **tabla**: tanto de 18 a 29 años, tanto de 30 a 44, tanto de 45 a 59. Esa tabla es, en el fondo, un modelo: dentro de cada tramo de edad la prima es la misma, y entre un tramo y el siguiente da un salto. Es fácil de explicar a un cliente y a un regulador, y no supone ninguna forma concreta para la relación entre la edad y el gasto: cada tramo tiene su propio nivel, sin obligarlos a estar sobre una recta ni sobre una parábola.

Construir ese modelo es convertir una variable numérica en una categórica, agrupando sus valores en intervalos. A eso se le llama **discretizar** la variable, y a cada intervalo, un **tramo** (en inglés, *bin*). Esta página explica cómo hacerlo, cómo meter los tramos en la regresión (como *dummies*, no como números), qué se pierde y cuándo compensa.

Seguimos con los 10 000 pacientes simulados de una aseguradora, con su edad, su IMC (índice de masa corporal), si fuman y su gasto médico anual en euros.

## De la edad a cinco tramos

Elegimos cinco tramos con sentido para una aseguradora: menores de edad (0–17), jóvenes (18–29), adultos (30–44 y 45–59) y mayores de 60 (60–69, la edad máxima de los datos). En pandas, `pd.cut` asigna cada valor a su tramo a partir de los **cortes**. Por defecto, cada intervalo incluye su extremo derecho y excluye el izquierdo, así que los cortes $-1, 17, 29, 44, 59, 69$ dan los intervalos $(-1, 17]$, $(17, 29]$, etc., que con edades enteras son 0–17, 18–29, 30–44, 45–59 y 60–69.

| Tramo | Pacientes | Gasto medio |
|---|---|---|
| 0–17 | 2 570 | 2 125 € |
| 18–29 | 1 756 | 1 943 € |
| 30–44 | 2 069 | 3 296 € |
| 45–59 | 2 183 | 5 484 € |
| 60–69 | 1 422 | 8 204 € |

La tabla ya cuenta la forma de la relación: el gasto es algo más bajo en los jóvenes que en los menores, y a partir de ahí crece cada vez más deprisa. Es la misma curva que el modelo cuadrático, con un mínimo hacia los 19 años, contada a escalones.

> 📘 **Definición: discretizar**
>
> **Discretizar** una variable numérica $X$ es sustituirla por una variable categórica cuyas categorías son intervalos de valores de $X$, los **tramos**, separados por unos **cortes** $c_0 < c_1 < \cdots < c_k$. La observación $i$ está en el tramo $j$ si $c_{j-1} < x_i \le c_j$. En la regresión, la variable con $k$ tramos entra como $k - 1$ *dummies*, con un tramo como referencia.

## Los tramos entran como dummies

Una vez creados los tramos, son una variable categórica como la región o el sexo, y entran en el modelo como cualquier otra: con una *dummy* por tramo salvo el de referencia. Con 0–17 como referencia y la *dummy* de fumador, el modelo ajustado es

$$\widehat{\text{gastos}} = 2125 - 497\, D_{18\text{–}29} + 831\, D_{30\text{–}44} + 3038\, D_{45\text{–}59} + 5741\, D_{60\text{–}69} + 1729 \cdot \text{fumador},$$

con $R^2 = 0.638$.

> ✏️ **Ejemplo resuelto: leer los coeficientes de los tramos**
>
> 1. **Intercepto (2 125 €):** es el gasto previsto en el tramo de referencia, 0–17 años, para un no fumador. Como en los datos no hay fumadores menores de edad, coincide con el gasto medio del tramo.
> 2. **$D_{18\text{–}29} = -497$:** a igual condición de fumador, un paciente de 18 a 29 años gasta, en promedio, 497 € menos que uno de 0 a 17. Cada coeficiente de un tramo es la diferencia con el tramo de referencia, no con el tramo anterior.
> 3. **Diferencia entre dos tramos que no son la referencia:** de 45–59 a 60–69, $5741 - 3038 = 2703$ € más. De 30–44 a 45–59, $3038 - 831 = 2207$ €. Los saltos crecen con la edad: la curva se acelera.
> 4. **Predicción:** un fumador de 50 años está en el tramo 45–59, así que $2125 + 3038 + 1729 = 6892$ €. Uno de 46 años tiene la misma predicción.

Si se prefiere otra referencia (por ejemplo, 18–29, el tramo de menor gasto), cambian los coeficientes de los tramos, pero no las predicciones, igual que con cualquier variable categórica.

### El error de codificar los tramos como números

`pd.cut` con `labels=False` no devuelve etiquetas, sino el número de cada tramo: 0, 1, 2, 3, 4. Si esa columna entra en la regresión tal cual, como un número, el modelo cambia por completo:

$$\widehat{\text{gastos}} = 1230 + 1385 \cdot \text{tramo} + 1355 \cdot \text{fumador}, \qquad R^2 = 0.542.$$

Con un solo coeficiente para el tramo, el modelo supone que **pasar de un tramo al siguiente suma siempre lo mismo**, 1 385 €: de 0–17 a 18–29, lo mismo que de 45–59 a 60–69. Es una recta sobre los números de los tramos, y además una recta sobre números arbitrarios: los tramos no tienen la misma anchura (18 años el primero, 12 el segundo, 15 los dos siguientes). Las predicciones para un no fumador lo muestran:

| Tramo | Como dummies | Como número 0–4 | Gasto medio real |
|---|---|---|---|
| 0–17 | 2 125 € | 1 230 € | 2 125 € |
| 18–29 | 1 628 € | 2 615 € | 1 943 € |
| 30–44 | 2 956 € | 4 001 € | 3 296 € |
| 45–59 | 5 163 € | 5 386 € | 5 484 € |
| 60–69 | 7 866 € | 6 772 € | 8 204 € |

(En los tres últimos tramos hay fumadores, por eso el gasto medio real queda por encima de la predicción para un no fumador.) El modelo numérico se queda corto con los menores y los mayores y se pasa con los jóvenes: es otra vez la recta del modelo base, con escalones. Codificar como número tiene sentido solo si de verdad se cree que cada tramo suma lo mismo, y casi nunca es así.

## Lo que se pierde dentro de cada tramo

Los tramos tienen un precio: dentro de cada uno, todos los pacientes son iguales. El modelo predice lo mismo para alguien de 30 años y para alguien de 44, aunque el modelo cuadrático (con $R^2 = 0.679$) prevea para un no fumador 2 079 € a los 30 y 3 589 € a los 44. Y entre 44 y 45 años, un solo año, la predicción salta más de 2 200 €. Ni el gasto real da ese salto el día del cumpleaños ni es plano durante quince años.

![Gastos médicos frente a la edad, con la predicción del modelo por tramos: un escalón por tramo para fumadores y no fumadores](img/tramos.png)

Por eso el modelo por tramos ajusta peor que el cuadrático (0.638 frente a 0.679) aunque use más coeficientes. Se puede afinar con tramos más estrechos: con tramos de 7 años, el $R^2$ sube a 0.672. Pero cada tramo es un coeficiente más que estimar, con menos datos en cada uno, y se acerca al riesgo del [sobreajuste](sobreajuste.md).

## Cuándo conviene discretizar

Discretizar no es una forma de mejorar el ajuste, que suele empeorar. Compensa en tres situaciones:

- **Cuando hay umbrales reales.** Si algo cambia de golpe en un valor, el escalón describe la realidad mejor que una curva suave: la mayoría de edad, la edad de jubilación, los tramos del impuesto sobre la renta, un descuento que se aplica a partir de 100 unidades, la edad a partir de la cual se puede conducir.
- **Cuando el modelo se tiene que explicar con una tabla.** Una tarifa por tramos de edad, una puntuación de riesgo por tramos de ingresos. A veces la regulación o el negocio lo exigen.
- **Cuando la forma de la relación es irregular** y no se parece a una recta, una parábola ni un logaritmo. Los tramos no imponen ninguna forma.

No conviene cuando la relación es suave y una transformación sencilla la describe (como la parábola de los gastos), ni con pocos datos, porque cada tramo necesita observaciones suficientes para estimar su nivel.

## Dónde poner los cortes

Hay dos formas de elegirlos. La mejor, cuando existe, es usar **cortes del negocio**: los de la tabla de primas, los de la normativa, los que ya usa la empresa. Así los tramos significan algo y los coeficientes se pueden explicar.

Si no hay cortes con sentido, se pueden usar **cuantiles**, de modo que cada tramo tenga el mismo número de observaciones. En pandas, `pd.qcut(x, q=5)` hace cinco tramos con un 20 % de los datos en cada uno (quintiles). Así ningún tramo se queda casi vacío.

Con cuantiles hay un detalle importante: los cortes se calculan **con los datos**, así que forman parte del modelo. Si el modelo se va a evaluar con un conjunto de prueba, los cortes se calculan solo con el conjunto de entrenamiento y después se aplican tal cual a la prueba, con `pd.cut` y esos cortes. Con los pacientes, partiendo los datos en un 80 % de entrenamiento y un 20 % de prueba, los quintiles de la edad en el entrenamiento son 14, 27, 42 y 56 años; aplicados a la prueba, dejan entre 368 y 422 pacientes en cada tramo, cerca del 20 % pero no exactamente. Si se calcularan los cuantiles con todos los datos, el modelo habría mirado la prueba antes de tiempo.

> ⚠️ **Errores frecuentes**
>
> - **Meter los tramos como números 0, 1, 2…** (`labels=False`). El modelo supone que cada tramo suma lo mismo que el anterior. Los tramos son categorías: van como *dummies*, con `C(tramo)` en la fórmula o `pd.get_dummies`.
> - **Leer el coeficiente de un tramo como la diferencia con el tramo anterior.** Es la diferencia con el tramo de referencia.
> - **Discretizar para "mejorar" el modelo.** Se pierde información: el ajuste suele empeorar frente a una transformación que siga la forma de la relación.
> - **Tramos con muy pocas observaciones.** Su coeficiente se estima mal y el intervalo es muy ancho. Junta tramos o usa cuantiles.
> - **Olvidar los extremos en `pd.cut`.** Un valor fuera de los cortes (o igual al primero, que queda excluido) recibe `NaN` y la fila desaparece del modelo sin avisar. Por eso el primer corte es $-1$ y no 0.
> - **Calcular los cortes por cuantiles con todos los datos** antes de separar el conjunto de prueba.

## En Python

Los gastos médicos simulados, con el mismo generador que el notebook de ejercicios:

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.model_selection import train_test_split


def gastos_medicos():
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
```

Los tramos con `pd.cut`, con etiquetas, y el resumen por tramo:

```python
cortes = [-1, 17, 29, 44, 59, 69]
etiquetas = ["0-17", "18-29", "30-44", "45-59", "60-69"]
df["tramo"] = pd.cut(df["edad"], bins=cortes, labels=etiquetas)
print(df.groupby("tramo", observed=True)["gastos"].agg(["count", "mean"]).round(0))
```

```text
       count    mean
tramo               
0-17    2570  2125.0
18-29   1756  1943.0
30-44   2069  3296.0
45-59   2183  5484.0
60-69   1422  8204.0
```

El modelo con los tramos como *dummies* (`C(tramo)`; la referencia es la primera categoría) y el mismo modelo con el número del tramo:

```python
por_tramos = smf.ols("gastos ~ C(tramo) + fumador", data=df).fit()
print(por_tramos.params.round(0))
```

```text
Intercept            2125.0
C(tramo)[T.18-29]    -497.0
C(tramo)[T.30-44]     831.0
C(tramo)[T.45-59]    3038.0
C(tramo)[T.60-69]    5741.0
fumador              1729.0
dtype: float64
```

```python
print(f"R² con dummies: {por_tramos.rsquared:.3f}")
```

```text
R² con dummies: 0.638
```

```python
df["tramo_num"] = pd.cut(df["edad"], bins=cortes, labels=False)   # 0, 1, 2, 3, 4
como_numero = smf.ols("gastos ~ tramo_num + fumador", data=df).fit()
print(como_numero.params.round(0))
```

```text
Intercept    1230.0
tramo_num    1385.0
fumador      1355.0
dtype: float64
```

```python
print(f"R² con el número del tramo: {como_numero.rsquared:.3f}")
```

```text
R² con el número del tramo: 0.542
```

```python
cuadratico = smf.ols("gastos ~ edad + I(edad**2) + fumador", data=df).fit()
print(f"R² del modelo cuadrático: {cuadratico.rsquared:.3f}")
```

```text
R² del modelo cuadrático: 0.679
```

Si se quiere otro tramo como referencia, se indica en la fórmula con `Treatment`:

```python
otra_ref = smf.ols('gastos ~ C(tramo, Treatment("18-29")) + fumador', data=df).fit()
print(otra_ref.params.round(0))
```

```text
Intercept                                1628.0
C(tramo, Treatment("18-29"))[T.0-17]      497.0
C(tramo, Treatment("18-29"))[T.30-44]    1329.0
C(tramo, Treatment("18-29"))[T.45-59]    3535.0
C(tramo, Treatment("18-29"))[T.60-69]    6239.0
fumador                                  1729.0
dtype: float64
```

Cortes por cuantiles calculados solo con el entrenamiento y aplicados a la prueba. `retbins=True` hace que `pd.qcut` devuelva también los cortes:

```python
train, test = train_test_split(df, test_size=0.2, random_state=42)
train_tramo, cortes_q = pd.qcut(train["edad"], q=5, retbins=True)
print("Cortes (entrenamiento):", cortes_q)
```

```text
Cortes (entrenamiento): [ 0. 14. 27. 42. 56. 69.]
```

```python
test_tramo = pd.cut(test["edad"], bins=cortes_q, include_lowest=True)
print(test_tramo.value_counts().sort_index())
```

```text
edad
(-0.001, 14.0]    422
(14.0, 27.0]      409
(27.0, 42.0]      417
(42.0, 56.0]      368
(56.0, 69.0]      384
Name: count, dtype: int64
```

> ✅ **Lo esencial**
>
> - Discretizar es agrupar una variable numérica en tramos con `pd.cut`; cada tramo tiene su propio nivel y el modelo no impone ninguna forma a la relación.
> - Los tramos entran como $k - 1$ *dummies*. Codificados como 0, 1, 2… el modelo supone que cada tramo suma lo mismo: con los gastos médicos, $R^2$ de 0.542 frente a 0.638.
> - Cada coeficiente de un tramo es la diferencia con el tramo de referencia, a igualdad de lo demás.
> - Dentro de un tramo todas las observaciones son iguales y entre tramos hay saltos: se pierde información, y el ajuste suele ser peor que con una transformación que siga la forma (0.638 frente a 0.679 del cuadrático).
> - Conviene con umbrales reales o cuando el modelo se explica con una tabla. Los cortes, mejor del negocio; si son cuantiles, se calculan solo con el entrenamiento.

## Ejercicios

**1.** Con los cortes $-1, 17, 29, 44, 59, 69$ y `pd.cut` con sus opciones por defecto, ¿en qué tramo queda un paciente de 17 años? ¿Y uno de 29? ¿Qué pasaría con un recién nacido (0 años) si el primer corte fuera 0?

<details>
<summary>✅ <b>Solución</b></summary>

Cada intervalo incluye su extremo derecho: el de 17 años queda en $(-1, 17]$, es decir, 0–17, y el de 29 en $(17, 29]$, 18–29. Si el primer corte fuera 0, el primer intervalo sería $(0, 17]$, que excluye el 0: el recién nacido recibiría `NaN` y su fila desaparecería del modelo sin avisar. Por eso se usa $-1$, o la opción `include_lowest=True`.

</details>

**2.** Con el modelo por tramos, $\widehat{\text{gastos}} = 2125 - 497\, D_{18\text{–}29} + 831\, D_{30\text{–}44} + 3038\, D_{45\text{–}59} + 5741\, D_{60\text{–}69} + 1729 \cdot \text{fumador}$, predice el gasto de un no fumador de 35 años y de un fumador de 62. ¿Cuánto más gasta, según el modelo, un paciente de 30–44 que uno de 18–29, a igual condición de fumador?

<details>
<summary>✅ <b>Solución</b></summary>

- No fumador de 35 años (tramo 30–44): $2125 + 831 = 2956$ €.
- Fumador de 62 años (tramo 60–69): $2125 + 5741 + 1729 = 9595$ €.
- De 18–29 a 30–44: $831 - (-497) = 1328$ € más. No es 831: ese es la diferencia con 0–17, la referencia.

</details>

**3.** Si se toma 18–29 como tramo de referencia, ¿cuáles serán el intercepto y los coeficientes de los demás tramos? ¿Cambia alguna predicción?

<details>
<summary>✅ <b>Solución</b></summary>

Cada coeficiente pasa a ser la diferencia con 18–29: a cada uno se le resta $-497$, es decir, se le suman 497. Quedan 0–17: $0 + 497 = 497$; 30–44: $831 + 497 = 1328$; 45–59: $3038 + 497 = 3535$; 60–69: $5741 + 497 = 6238$. El intercepto pasa a ser el nivel de 18–29: $2125 - 497 = 1628$. (Con los coeficientes sin redondear, statsmodels da 1 329 y 6 239 en lugar de 1 328 y 6 238.) El coeficiente de fumador (1 729) no cambia, ni ninguna predicción: es el mismo modelo con otro punto de partida.

</details>

**4.** Un compañero ha creado los tramos con `labels=False` y su modelo da $\widehat{\text{gastos}} = 1230 + 1385 \cdot \text{tramo} + 1355 \cdot \text{fumador}$. Explica qué supone este modelo y por qué ajusta peor ($R^2 = 0.542$ frente a 0.638). ¿Qué cambiarías en el código?

<details>
<summary>✅ <b>Solución</b></summary>

El modelo trata el número del tramo (0 a 4) como una cantidad: supone que pasar de un tramo al siguiente suma siempre 1 385 €, sea de 0–17 a 18–29 o de 45–59 a 60–69. Pero los gastos bajan del primer tramo al segundo y luego suben cada vez más (los saltos con *dummies* son $-497$, $+1328$, $+2207$ y $+2703$). Una recta sobre los números de los tramos no puede seguir esa forma, y además esos números no significan nada: los tramos tienen anchuras distintas. Hay que crear los tramos con etiquetas (`labels=[...]`) y meterlos como categoría, con `C(tramo)` en la fórmula o con `pd.get_dummies(..., drop_first=True)`.

</details>

**5.** Una cadena de gimnasios quiere modelar la probabilidad de baja según la edad del socio. El analista duda entre la edad con su cuadrado o tramos de edad. El director comercial pide poder decir a los gerentes "en este grupo de edad, el riesgo es tal". Hay 400 socios en los datos. ¿Qué recomendarías y cómo pondrías los cortes?

<details>
<summary>✅ <b>Solución</b></summary>

La petición del director favorece los tramos: el resultado se explica con una tabla por grupo de edad. Pero con 400 socios no se pueden hacer muchos tramos, porque cada uno necesita observaciones suficientes para estimar su nivel; cuatro o cinco tramos dejan unos 80 a 100 socios en cada uno. Los cortes, mejor los que ya usa el negocio (por ejemplo, las tarifas joven, adulto y sénior del gimnasio), para que cada coeficiente tenga un significado. Si no hay cortes con sentido, cuantiles, calculados solo con los datos de entrenamiento. Conviene comparar con el modelo cuadrático en datos de prueba: si el de tramos predice mucho peor, se puede usar el cuadrático para predecir y resumir sus predicciones por grupos de edad para los gerentes.

</details>

**6.** Un analista calcula los quintiles de la edad con los 10 000 pacientes, crea los tramos y después parte los datos en entrenamiento y prueba para evaluar el modelo. ¿Qué problema tiene? ¿Cómo debería hacerlo?

<details>
<summary>✅ <b>Solución</b></summary>

Los cortes por cuantiles se han calculado con todos los datos, incluido el conjunto de prueba: el modelo ha usado información de la prueba antes de evaluarse, y el error de prueba deja de ser una medida honesta de cómo funcionará con datos nuevos. Con 10 000 pacientes el efecto será pequeño, pero con pocos datos o con transformaciones más elaboradas puede ser importante. Lo correcto es partir primero, calcular los cortes con el entrenamiento (`pd.qcut(train["edad"], q=5, retbins=True)`) y aplicar esos mismos cortes a la prueba con `pd.cut(test["edad"], bins=cortes, include_lowest=True)`. Algunos valores de la prueba pueden quedar fuera de los cortes (más pequeños o más grandes que todos los del entrenamiento); hay que decidir qué hacer con ellos, por ejemplo, ampliar el primer y el último corte.

</details>

[← Logaritmos](logaritmos.md) [Siguiente: Sobreajuste →](sobreajuste.md)
