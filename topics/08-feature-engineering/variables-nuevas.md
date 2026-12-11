# 8.1 Por qué crear variables nuevas

> Versión web, con demos interactivas: <https://alberpro.com/nebrija-mpan/topics/08-feature-engineering/variables-nuevas/>

> ℹ️ **Lo que necesitas antes**
>
> La [regresión lineal múltiple](../06-regresion-lineal-multiple/modelo.md): cómo se interpreta cada coeficiente con las demás variables constantes y cómo se incluyen [predictores categóricos con variables indicadoras](../06-regresion-lineal-multiple/modelo.md#predictores-categóricos-variables-indicadoras). También el [diagnóstico con los residuos](../06-regresion-lineal-multiple/diagnostico.md), porque es lo que dice qué transformación probar.

## Una aseguradora que quiere fijar primas

Una aseguradora de salud quiere predecir cuánto gastará cada cliente nuevo en un año, para fijar su prima. Tiene los datos de 10 000 pacientes (simulados, con una semilla fija): su edad, su sexo, su IMC (*índice de masa corporal*: el peso en kg dividido entre la altura en metros al cuadrado), si fuma, la región en la que vive (Norte o Sur) y el gasto médico anual en euros. Son los mismos datos del notebook de ejercicios del tema.

| | edad | sexo | IMC | fumador | región | gastos (€) |
|---|---|---|---|---|---|---|
| Paciente 1 | 51 | M | 35.1 | 0 | Sur | 3853 |
| Paciente 2 | 14 | F | 33.4 | 0 | Norte | 889 |
| Paciente 3 | 60 | M | 23.8 | 0 | Norte | 7385 |

El gasto medio es de 3933 €, pero varía mucho: la mitad de los pacientes gasta menos de 3368 € y uno de cada cuatro, más de 5658 €. Un 14 % de los pacientes fuma (todos son mayores de 18 años).

Lo primero que haría cualquiera con lo que sabemos de regresión múltiple es un modelo con las dos variables que más parecen influir, la edad y el tabaco:

$$\text{gastos} = \beta_0 + \beta_1\, \text{edad} + \beta_2\, \text{fumador} + \varepsilon.$$

Con los 10 000 pacientes, la estimación por mínimos cuadrados da

$$\widehat{\text{gastos}} = 478 + 94.4 \cdot \text{edad} + 1383 \cdot \text{fumador},$$

con $R^2 = 0.527$ y un error típico de los residuos de 1941 €. Cada año de edad se asocia con 94 € más de gasto, y fumar, con 1383 € más a igual edad. Todos los coeficientes tienen p-valores prácticamente nulos. Parece un buen modelo, pero el gráfico cuenta otra historia.

![Gastos médicos frente a la edad, con las rectas del modelo lineal para fumadores y no fumadores](img/lineal.png)

El modelo dibuja dos rectas paralelas, una para los fumadores y otra para los no fumadores. Los puntos no siguen una recta: el gasto baja un poco en la infancia, es más o menos plano hasta los 30 años y después crece cada vez más deprisa. La recta pasa por encima de los jóvenes y por debajo de los niños y de los mayores.

## Los residuos dibujan una U

El [diagnóstico](../06-regresion-lineal-multiple/diagnostico.md#residuos-frente-a-valores-ajustados-linealidad-y-varianza) lo confirma. Si dibujamos los residuos $e_i = y_i - \hat{y}_i$ frente a la edad y calculamos su media en cada grupo de edad, la media debería estar cerca de cero en todos los grupos. No lo está:

![Residuos del modelo lineal frente a la edad, con el residuo medio por tramos de 5 años](img/residuos_lineal.png)

| Edad | 0–9 | 10–19 | 20–29 | 30–39 | 40–49 | 50–59 | 60–69 |
|---|---|---|---|---|---|---|---|
| Residuo medio (€) | +1676 | −280 | −1049 | −924 | −781 | +29 | +1373 |

El modelo se queda corto en 1676 € con los menores de 10 años y en 1373 € con los mayores de 60, y se pasa en unos 1000 € con los de 20 a 40 años. Son errores **sistemáticos**: no son ruido, sino una forma que el modelo no puede seguir. Para la aseguradora significa cobrar de más a los jóvenes, que se irán a la competencia, y de menos a los mayores, con los que perderá dinero.

El $R^2$ de 0.527 y los p-valores no avisaban de nada de esto. Un $R^2$ dice cuánta variabilidad explica el modelo, no si la forma del modelo es la correcta; los p-valores dicen que la edad influye, no **cómo** influye.

## Lineal en los coeficientes, no en las variables

La solución no es abandonar la regresión lineal. Basta con darle al modelo columnas nuevas, calculadas a partir de las que ya tenemos. Por ejemplo, el cuadrado de la edad:

$$\text{gastos} = \beta_0 + \beta_1\, \text{edad} + \beta_2\, \text{edad}^2 + \beta_3\, \text{fumador} + \varepsilon.$$

Como función de la edad, esto es una parábola, no una recta. Pero sigue siendo un **modelo lineal**: el gasto es una suma de coeficientes multiplicados por columnas, y la columna $\text{edad}^2$ es, para el modelo, una variable más, como si la hubiéramos medido. Se estima con los mismos mínimos cuadrados, se lee con el mismo `summary()` y valen los mismos contrastes. En la [página siguiente](polinomios-interacciones.md) veremos que con esta sola columna el $R^2$ sube de 0.527 a 0.679.

> 📘 **Definición: modelo lineal y *feature engineering***
>
> Un modelo de regresión es **lineal** si es lineal en sus coeficientes: $Y = \beta_0 + \beta_1 Z_1 + \cdots + \beta_p Z_p + \varepsilon$, donde cada $Z_j$ es una columna de datos. Las columnas $Z_j$ pueden ser variables originales o **funciones** de ellas: $X^2$, $\log X$, $X_1 \times X_2$, una indicadora de categoría o de tramo. Cada variable que entra en el modelo se llama *feature* (característica), y el trabajo de construir esas columnas a partir de los datos originales se llama ***feature engineering*** (ingeniería de variables).

Lo que no sería lineal es un modelo como $Y = \beta_0 + e^{\beta_1 X} + \varepsilon$ o $Y = \beta_0 X^{\beta_1}$, en los que un coeficiente aparece dentro de una función: así escritos, necesitan otros métodos de estimación. (El segundo, tomando logaritmos, pasa a ser $\log Y = \log \beta_0 + \beta_1 \log X$, que sí es lineal; es uno de los trucos de la [página de logaritmos](logaritmos.md).)

¿Por qué no usar directamente un modelo más flexible? Porque el modelo lineal con buenas columnas conserva todo lo que lo hace útil en un negocio: cada coeficiente se puede interpretar y explicar, los intervalos y contrastes siguen valiendo, y se estima en un instante. Además, la transformación adecuada suele salir de lo que sabemos del problema: que el gasto médico se dispara con la edad, que el efecto del tabaco se acumula con los años o que la demanda reacciona a los cambios de precio en porcentaje.

## Variables categóricas: el primer caso de variables nuevas

La transformación más habitual es tan básica que no solemos pensar en ella como tal: convertir una variable con categorías en columnas numéricas. Una variable con $k$ categorías entra en el modelo con $k - 1$ **variables indicadoras** o *dummies*, que valen 1 si la observación es de esa categoría y 0 si no. La categoría sin indicadora es la **referencia**: su nivel queda en el intercepto, y el coeficiente de cada indicadora es la diferencia media entre su categoría y la referencia, con las demás variables constantes. Si se incluyen las $k$ indicadoras junto al intercepto, suman 1 en cada fila y el modelo no se puede estimar (la trampa de las variables indicadoras, explicada en la [regresión múltiple](../06-regresion-lineal-multiple/modelo.md#predictores-categóricos-variables-indicadoras)).

En los datos de la aseguradora hay dos variables categóricas, el sexo (F, M) y la región (Norte, Sur), y cada una entra con una indicadora. En pandas se crean con `get_dummies`:

```python
X = pd.get_dummies(df, columns=["sexo", "region"], drop_first=True)
```

El argumento `drop_first=True` quita la primera categoría por orden alfabético, que pasa a ser la referencia: quedan las columnas `sexo_M` (referencia: F) y `region_Sur` (referencia: Norte). Sin `drop_first=True` saldrían las cuatro columnas, y con el intercepto caeríamos en la trampa. En una fórmula de statsmodels, `C(region)` crea las indicadoras sin tocar el `DataFrame`, con la misma regla para la referencia.

> ✏️ **Ejemplo resuelto: sexo y región en el modelo de gastos**
>
> Con edad, tabaco, IMC, sexo y región, el modelo lineal (sin transformar la edad todavía) da
> $$\widehat{\text{gastos}} = -323 + 94.3 \cdot \text{edad} + 1382 \cdot \text{fumador} + 30.5 \cdot \text{IMC} - 104.5 \cdot \text{sexo\_M} - 7.5 \cdot \text{region\_Sur},$$
> con $R^2 = 0.532$.
>
> - **Sexo.** A igual edad, tabaco, IMC y región, los hombres gastan en promedio 104.5 € menos que las mujeres (la referencia). El p-valor es 0.007: la diferencia es pequeña, pero los datos la distinguen de cero.
> - **Región.** Los pacientes del Sur gastan 7.5 € menos que los del Norte, con un p-valor de 0.85: no hay evidencia de diferencia de nivel entre regiones.
> - **Ajuste.** El $R^2$ apenas sube de 0.527 a 0.532 al añadir tres variables. El problema principal del modelo no es que le falten variables, sino que la edad entra con una forma equivocada.

Hay un caso que se escapa con facilidad: las variables categóricas **codificadas con números**. Una región guardada como 1, 2, 3, un código de producto o un tramo de edad numerado de 0 a 4 parecen números, y si entran así en el modelo, este les pone un único coeficiente. Eso supone que pasar de la categoría 1 a la 2 tiene el mismo efecto que pasar de la 2 a la 3, y que la 3 está "el doble de lejos" de la 1 que la 2. Casi nunca tiene sentido. Antes de modelar hay que preguntarse, para cada columna, si sus valores son cantidades o etiquetas; si son etiquetas, van como indicadoras (`C(region)` en la fórmula, o `get_dummies(..., columns=["region"])`, que funciona igual con números). La página de [tramos](tramos.md) muestra cuánto se pierde al tratar como número una variable que no lo es.

## Qué transformación probar en cada caso

Las páginas siguientes recorren las transformaciones más útiles. Cada una responde a un síntoma concreto en los datos o en los residuos, y conviene probar primero la que sugiere el síntoma, no todas a la vez.

| Lo que vemos | Qué probar | Dónde |
|---|---|---|
| Una variable con categorías (región, sexo, códigos) | Variables indicadoras | Esta página |
| Curva en los residuos frente a una variable $X$ | Añadir $X^2$ | [Polinomios e interacciones](polinomios-interacciones.md) |
| El efecto de $X$ es distinto en cada grupo | Una interacción $X \times Z$ | [Polinomios e interacciones](polinomios-interacciones.md#interacciones-el-efecto-de-una-variable-depende-de-otra) |
| Efectos en porcentaje (precios, ingresos, salarios) | Logaritmos en $Y$ y/o en $X$ | [Logaritmos](logaritmos.md) |
| Embudo en los residuos, $Y$ muy asimétrica | Usar $\log Y$ | [Logaritmos](logaritmos.md) |
| Saltos o umbrales (mayoría de edad, jubilación, tramos fiscales) | Tramos de $X$ como indicadoras | [Tramos](tramos.md) |

Cada transformación añade columnas, y cada columna es un coeficiente más que estimar con los mismos datos. El ajuste con los datos de entrenamiento siempre mejora, pero eso no garantiza que el modelo prediga mejor a los clientes nuevos. Cómo comprobarlo es el tema de la página de [sobreajuste](sobreajuste.md).

> ⚠️ **Errores frecuentes**
>
> - **Dar por bueno un modelo porque el $R^2$ es razonable y los p-valores pequeños.** Ninguno de los dos dice si la forma del modelo es correcta; los residuos sí.
> - **Pensar que un modelo con $X^2$ o $\log X$ ya no es una regresión lineal.** Lo es: lineal en los coeficientes. Se estima y se interpreta con las mismas herramientas.
> - **Olvidar `drop_first=True`** al crear indicadoras para un modelo con intercepto.
> - **Dejar como número una variable que es una etiqueta** (códigos de zona, de producto, tramos numerados).
> - **Probar transformaciones a ciegas** hasta que suba el $R^2$. Cada una debe responder a un síntoma o a algo que se sabe del problema.

## En Python

Los datos se generan con el mismo código que el notebook de ejercicios. El modelo lineal base y sus residuos por grupos de edad:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf


def gastos_medicos():
    """Gastos médicos simulados: el mismo generador que el notebook de ejercicios."""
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
print(df.head(3).round(1))
```

```text
   edad sexo   imc  fumador region  gastos
0    51    M  35.1        0    Sur  3853.4
1    14    F  33.4        0  Norte   889.0
2    60    M  23.8        0  Norte  7384.6
```

```python
print(df["gastos"].describe().round(0))
```

```text
count    10000.0
mean      3933.0
std       2822.0
min        100.0
25%       1785.0
50%       3368.0
75%       5658.0
max      19235.0
Name: gastos, dtype: float64
```

```python
base = smf.ols("gastos ~ edad + fumador", data=df).fit()
print(base.params.round(2))
```

```text
Intercept     478.49
edad           94.36
fumador      1382.80
dtype: float64
```

```python
print(f"R2 = {base.rsquared:.3f}, error típico = {np.sqrt(base.mse_resid):.0f} €")
```

```text
R2 = 0.527, error típico = 1941 €
```

```python
# Residuo medio por décadas de edad: debería estar cerca de 0 en todas
print(base.resid.groupby(df["edad"] // 10 * 10).mean().round(0))
```

```text
edad
0     1676.0
10    -280.0
20   -1049.0
30    -924.0
40    -781.0
50      29.0
60    1373.0
dtype: float64
```

El gráfico de los residuos frente a la edad, con su media por tramos de 5 años:

```python
tramo5 = df["edad"] // 5 * 5 + 2.5
media = base.resid.groupby(tramo5).mean()
muestra = df.sample(1500, random_state=1)

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.scatter(muestra["edad"], base.resid[muestra.index], alpha=0.3, s=10, color="gray")
ax.plot(media.index, media.values, color="#c8102e", lw=3, marker="o", label="Residuo medio")
ax.axhline(0, color="black", ls="--", lw=1)
ax.set_xlabel("Edad (años)")
ax.set_ylabel("Residuo (€)")
ax.legend()
plt.show()
```

![Figura generada por el código](img/resultados/variables-nuevas-1.svg)

Las indicadoras, con pandas y con una fórmula. Los dos modelos son el mismo:

```python
X = pd.get_dummies(df, columns=["sexo", "region"], drop_first=True)
print(X.columns.tolist())
```

```text
['edad', 'imc', 'fumador', 'gastos', 'sexo_M', 'region_Sur']
```

```python
con_categorias = smf.ols("gastos ~ edad + fumador + imc + C(sexo) + C(region)", data=df).fit()
print(pd.DataFrame({"coef": con_categorias.params, "p-valor": con_categorias.pvalues}).round(3))
```

```text
                      coef  p-valor
Intercept         -323.216    0.002
C(sexo)[T.M]      -104.512    0.007
C(region)[T.Sur]    -7.461    0.847
edad                94.340    0.000
fumador           1382.310    0.000
imc                 30.498    0.000
```

```python
print(f"R2 = {con_categorias.rsquared:.3f}")
```

```text
R2 = 0.532
```

> ✅ **Lo esencial**
>
> - Un modelo con buen $R^2$ y p-valores pequeños puede tener la forma equivocada: los residuos frente a cada variable lo muestran. Con los gastos médicos, el modelo lineal deja una U: se queda corto con niños y mayores y se pasa con los jóvenes.
> - Un modelo es lineal si lo es en los **coeficientes**. Las columnas pueden ser transformaciones de las variables originales ($X^2$, $\log X$, $X \times Z$, indicadoras), y se estima e interpreta igual.
> - Construir esas columnas es el *feature engineering*. Cada transformación debe responder a un síntoma de los residuos o a algo que se sabe del problema.
> - Una variable con $k$ categorías entra con $k - 1$ indicadoras (`get_dummies(..., drop_first=True)` o `C()` en una fórmula). Los códigos numéricos que son etiquetas también son categorías.

## Ejercicios

**1.** ¿Cuáles de estos modelos son lineales (se pueden estimar por mínimos cuadrados como una regresión lineal)? (a) $Y = \beta_0 + \beta_1 X + \beta_2 X^2 + \varepsilon$; (b) $Y = \beta_0 + \beta_1 \log X + \varepsilon$; (c) $Y = \beta_0 + \beta_1 X_1 + \beta_2 X_1 X_2 + \varepsilon$; (d) $Y = \beta_0 + X^{\beta_1} + \varepsilon$.

<details>
<summary>✅ <b>Solución</b></summary>

(a), (b) y (c) son lineales: cada coeficiente multiplica a una columna que se puede calcular de antemano ($X^2$, $\log X$, $X_1 X_2$). (d) no lo es: el coeficiente $\beta_1$ está en el exponente, y no hay forma de escribir el modelo como una suma de coeficientes por columnas fijas.

</details>

**2.** Un analista crea las indicadoras de la región con `pd.get_dummies(df, columns=["region"])`, sin más argumentos, y ajusta un modelo con intercepto, la edad y las dos columnas `region_Norte` y `region_Sur`. ¿Qué problema tiene? ¿Cómo se arregla?

<details>
<summary>✅ <b>Solución</b></summary>

Sin `drop_first=True` salen las dos indicadoras, y en cada fila suman 1, exactamente igual que la columna del intercepto: hay colinealidad perfecta y los coeficientes no están definidos (algunos programas dan error, otros devuelven valores sin sentido). Se arregla con `drop_first=True`, que deja solo `region_Sur` con el Norte como referencia, o usando `C(region)` en una fórmula.

</details>

**3.** En el modelo con sexo y región, el coeficiente de `sexo_M` es $-104.5$ con p-valor 0.007 y el de `region_Sur` es $-7.5$ con p-valor 0.85. Interpreta los dos. Si se cambiara la referencia del sexo a M, ¿qué coeficiente tendría `sexo_F`?

<details>
<summary>✅ <b>Solución</b></summary>

A igual edad, tabaco, IMC y región, los hombres gastan en promedio 104.5 € menos que las mujeres, y la diferencia es significativa al 5 %. Los pacientes del Sur gastan 7.5 € menos que los del Norte a igualdad de lo demás, pero con un p-valor de 0.85 los datos no distinguen esa diferencia de cero. Con M como referencia, el coeficiente de `sexo_F` sería $+104.5$: la misma diferencia contada al revés. Las predicciones no cambian.

</details>

**4.** Una cadena de tiendas guarda el tipo de tienda como 1 (calle), 2 (centro comercial) y 3 (aeropuerto), y un compañero ajusta $\widehat{\text{ventas}} = 200 + 50 \cdot \text{tipo}$. ¿Qué supone este modelo sobre la diferencia entre las tiendas de aeropuerto y las de calle? ¿Cómo debería incluirse el tipo?

<details>
<summary>✅ <b>Solución</b></summary>

El modelo supone que cada "unidad" de tipo suma 50: el centro comercial vende 50 más que la calle, y el aeropuerto 50 más que el centro comercial, es decir, 100 más que la calle. Esa estructura la impone la codificación, no los datos: si el aeropuerto vendiera menos que el centro comercial, el modelo no podría reflejarlo. El tipo debe entrar como dos indicadoras (por ejemplo, centro comercial y aeropuerto, con la calle como referencia), cada una con su coeficiente: `C(tipo)` en la fórmula.

</details>

**5.** En el modelo lineal de gastos, el residuo medio es +1676 € en los menores de 10 años y +1373 € en los de 60 a 69. ¿Qué significan esos números para la aseguradora si fija la prima con este modelo? ¿Por qué un $R^2$ más alto, conseguido añadiendo el sexo y la región, no resuelve el problema?

<details>
<summary>✅ <b>Solución</b></summary>

Un residuo medio positivo significa que el gasto real supera, en promedio, al previsto: el modelo infravalora en unos 1700 € el gasto de los niños y en unos 1400 € el de los mayores, así que sus primas serían demasiado bajas y la aseguradora perdería dinero con ellos. Al revés, los de 20 a 40 años pagarían de más (residuos medios de unos −1000 €). Añadir sexo y región sube el $R^2$ de 0.527 a 0.532, pero no cambia la forma en que entra la edad: las rectas siguen siendo rectas, y el error sistemático por edad sigue ahí. Hace falta una columna que permita la curva, como $\text{edad}^2$.

</details>

[← Volver al tema](index.md) [Siguiente: Polinomios e interacciones →](polinomios-interacciones.md)
