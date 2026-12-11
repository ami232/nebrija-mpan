# 8.2 Polinomios e interacciones

> Versión web, con demos interactivas: <https://alberpro.com/nebrija-mpan/topics/08-feature-engineering/polinomios-interacciones/>

> ℹ️ **Lo que necesitas antes**
>
> [Por qué crear variables nuevas](variables-nuevas.md): el caso de los gastos médicos y la idea de que un modelo es lineal en los coeficientes aunque sus columnas sean transformaciones. De la regresión múltiple, la [interpretación de los coeficientes](../06-regresion-lineal-multiple/modelo.md#interpretar-los-coeficientes-manteniendo-constantes-las-demás) y la [primera aproximación a las interacciones](../06-regresion-lineal-multiple/modelo.md#interacciones-cuando-el-efecto-depende-de-otra-variable).

## Cuando el efecto de una variable no es constante

El modelo lineal de los gastos médicos, $\widehat{\text{gastos}} = 478 + 94.4 \cdot \text{edad} + 1383 \cdot \text{fumador}$, dice que cada año de edad añade 94.4 € al gasto, tenga el paciente 5 años o 65. Los datos dicen otra cosa: en la infancia el gasto baja, entre los 20 y los 30 apenas cambia y a partir de los 50 crece muy deprisa. El efecto de un año más **depende de la edad**. Los residuos del modelo lo mostraban con una U clara.

Hay además una segunda forma en la que el efecto de la edad puede no ser constante: que sea distinto en distintos grupos de pacientes. Es razonable pensar que el gasto de un fumador crece con la edad más deprisa que el de un no fumador, porque los daños del tabaco se acumulan con los años. Las dos situaciones tienen solución con columnas nuevas: el cuadrado de la variable para la primera y el producto de dos variables, una **interacción**, para la segunda.

## Términos cuadráticos

Una parábola es la curva más sencilla que puede bajar y luego subir, o subir y luego bajar. Para que el modelo la permita basta con añadir el cuadrado de la variable como una columna más:

$$Y = \beta_0 + \beta_1 X + \beta_2 X^2 + \varepsilon.$$

El signo de $\beta_2$ dice hacia dónde se abre la parábola. Con $\beta_2 > 0$ se abre hacia arriba y tiene un **mínimo**: es el caso de los gastos médicos, o de los costes unitarios de una fábrica, que bajan con la producción hasta que la saturación los hace subir. Con $\beta_2 < 0$ se abre hacia abajo y tiene un **máximo**: es el caso de los **rendimientos decrecientes**, como las ventas frente a la publicidad o la productividad frente a las horas de trabajo, que crecen cada vez menos hasta que empiezan a bajar.

> 📘 **Definición: modelo cuadrático**
>
> El **modelo cuadrático** en $X$ es $Y = \beta_0 + \beta_1 X + \beta_2 X^2 + \varepsilon$, donde $X^2$ entra como una columna más y se estima por mínimos cuadrados. Si $\beta_2 \neq 0$, la curva tiene un mínimo ($\beta_2 > 0$) o un máximo ($\beta_2 < 0$) en
> $$X^* = -\frac{\beta_1}{2\beta_2}.$$
> Al pasar de $X$ a $X + 1$, con las demás variables constantes, $Y$ cambia en promedio
> $$\Delta Y = \beta_1 + \beta_2 (2X + 1),$$
> una cantidad que depende de $X$.

Las dos fórmulas salen de cuentas sencillas. El cambio al pasar de $X$ a $X+1$ es $\beta_1 (X+1) + \beta_2 (X+1)^2 - \beta_1 X - \beta_2 X^2 = \beta_1 + \beta_2 (2X + 1)$. El mínimo o el máximo está donde la pendiente de la curva vale cero; la pendiente es la derivada, $\beta_1 + 2\beta_2 X$, y se anula en $X^* = -\beta_1 / (2\beta_2)$.

La consecuencia práctica es que **$\beta_1$ y $\beta_2$ no se interpretan por separado**. $\beta_1$ ya no es "el efecto de un año más": es la pendiente de la curva en $X = 0$, que puede quedar fuera de los datos o no tener interés. Lo que se interpreta es la curva: dónde está su mínimo o su máximo y cuánto cambia $Y$ en los valores de $X$ que importan.

> ✏️ **Ejemplo resuelto: la edad y los gastos médicos**
>
> Con la edad, su cuadrado y el tabaco, los 10 000 pacientes dan
> $$\widehat{\text{gastos}} = 2877 - 118.3 \cdot \text{edad} + 3.06 \cdot \text{edad}^2 + 1774 \cdot \text{fumador}.$$
>
> 1. **Ajuste.** El $R^2$ sube de 0.527 a 0.679 y el error típico baja de 1941 € a 1600 €, con una sola columna más. El coeficiente de $\text{edad}^2$ tiene un estadístico $t$ de 68.6: la curvatura es clarísima.
> 2. **Forma.** $\beta_2 = 3.06 > 0$: la parábola se abre hacia arriba y tiene un mínimo en
> $$\text{edad}^* = -\frac{-118.3}{2 \cdot 3.06} \approx 19 \text{ años}.$$
> Los gastos bajan durante la infancia, tocan fondo hacia los 19 años y después crecen.
> 3. **Efecto de un año más**, en tres edades:
>
>     | De… | Cambio del gasto | Cálculo |
>     |---|---|---|
>     | 10 a 11 años | −54 € | $-118.3 + 3.06 \cdot 21$ |
>     | 30 a 31 años | +68 € | $-118.3 + 3.06 \cdot 61$ |
>     | 60 a 61 años | +252 € | $-118.3 + 3.06 \cdot 121$ |
>
>     A los 60, un año más cuesta casi cuatro veces lo que a los 30. El modelo lineal daba 94.4 € en todas las edades: demasiado para los jóvenes y demasiado poco para los mayores.
> 4. **Predicciones** para un no fumador: 2877 € a los 0 años, 1732 € en el mínimo, 3035 € a los 40 y 6781 € a los 60.

![Gastos médicos frente a la edad, con las parábolas del modelo cuadrático para fumadores y no fumadores](img/cuadratico.png)

El fumador sigue sumando una cantidad fija, 1774 €, a cualquier edad: las dos parábolas son paralelas. Lo arreglaremos con una interacción.

Dos precauciones con los términos cuadráticos. La primera, que una parábola sigue subiendo (o bajando) sin límite fuera de los datos: el mínimo en 19 años tiene sentido porque hay pacientes de 0 a 69 años, pero predecir con la curva para 90 años sería extrapolar. La segunda, que el mínimo o el máximo puede caer fuera del rango de los datos; en ese caso la parábola solo está describiendo una curva que se acelera o se frena, y $X^*$ no significa nada.

### Más grados y más variables: `PolynomialFeatures`

Se puede ir más allá del cuadrado: un término $X^3$ permite curvas con dos cambios de dirección, y en general un **polinomio de grado $d$** usa $X, X^2, \ldots, X^d$. Con varias variables, un polinomio de grado 2 incluye también los productos de cada par de variables, que son interacciones. Crear esas columnas a mano es tedioso, y scikit-learn lo hace con `PolynomialFeatures`:

```python
from sklearn.preprocessing import PolynomialFeatures
poly = PolynomialFeatures(degree=2, include_bias=False)
X_poly = poly.fit_transform(X)
```

`include_bias=False` evita que añada una columna de unos, porque `LinearRegression` ya pone el intercepto. Con las cinco variables de la aseguradora (edad, IMC, fumador, `sexo_M` y `region_Sur`), el grado 2 produce 20 columnas: las 5 originales, sus 5 cuadrados y los 10 productos de dos variables distintas. El número crece muy deprisa con el grado:

| Grado | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Columnas | 5 | 20 | 55 | 125 | 251 |

Cada columna es un coeficiente más que estimar con los mismos datos. Con 10 000 pacientes no es un problema, pero con unos cientos el modelo empieza a ajustarse al ruido; la página de [sobreajuste](sobreajuste.md) lo mide. Además, `PolynomialFeatures` crea columnas sin sentido, como el cuadrado de una variable 0/1 (`fumador^2` es exactamente `fumador`), y columnas cuyo coeficiente nadie sabrá interpretar. Para un modelo que hay que explicar, es mejor elegir a mano los pocos términos que tienen sentido, como $\text{edad}^2$ o la interacción que viene a continuación.

## Interacciones: el efecto de una variable depende de otra

En el modelo cuadrático, ser fumador suma 1774 € a cualquier edad. Pero el gráfico sugiere que la diferencia entre fumadores y no fumadores crece con los años: a los 25 casi no se distinguen, y a los 65 los fumadores están muy por encima. Para que el modelo lo permita se añade el **producto** de las dos variables:

$$\text{gastos} = \beta_0 + \beta_1\, \text{edad} + \beta_2\, \text{edad}^2 + \beta_3\, \text{fumador} + \beta_4\, (\text{edad} \times \text{fumador}) + \varepsilon.$$

Para entenderlo, basta con escribir el modelo para cada grupo. En los no fumadores, $\text{fumador} = 0$ y los dos últimos términos desaparecen: queda la parábola $\beta_0 + \beta_1\, \text{edad} + \beta_2\, \text{edad}^2$. En los fumadores, $\text{fumador} = 1$, y queda $(\beta_0 + \beta_3) + (\beta_1 + \beta_4)\, \text{edad} + \beta_2\, \text{edad}^2$. La interacción cambia la pendiente de la edad en los fumadores: cada año de edad suma $\beta_4$ euros más que en los no fumadores.

> 📘 **Definición: interacción**
>
> Una **interacción** entre $X$ y $Z$ es la columna $X \times Z$ en el modelo $Y = \beta_0 + \beta_1 X + \beta_2 Z + \beta_3 (X \times Z) + \varepsilon$. Con ella, el efecto de $X$ sobre $Y$ deja de ser constante y pasa a depender de $Z$: al aumentar $X$ en una unidad con $Z$ fijo, $Y$ cambia en $\beta_1 + \beta_3 Z$. Si $Z$ es una indicadora, $\beta_3$ es la diferencia de pendientes entre el grupo $Z = 1$ y el grupo $Z = 0$. El efecto es simétrico: la diferencia entre $Z = 1$ y $Z = 0$ también depende de $X$, y vale $\beta_2 + \beta_3 X$.

> ✏️ **Ejemplo resuelto: la edad y el tabaco**
>
> El modelo con la interacción da
> $$\widehat{\text{gastos}} = 2814 - 100.4 \cdot \text{edad} + 2.71 \cdot \text{edad}^2 - 1764 \cdot \text{fumador} + 81.5 \cdot (\text{edad} \times \text{fumador}).$$
>
> 1. **La interacción.** $\hat\beta_4 = 81.5$, con un error estándar de 3.0 y un p-valor prácticamente nulo: en los fumadores, cada año de edad cuesta 81.5 € más que en los no fumadores. De los 40 a los 41 años, el gasto previsto sube 119 € en un no fumador y 200 € en un fumador.
> 2. **La diferencia entre fumar y no fumar** a una edad dada es $\hat\beta_3 + \hat\beta_4 \cdot \text{edad} = -1764 + 81.5 \cdot \text{edad}$:
>
>     | Edad | No fumador | Fumador | Diferencia |
>     |---|---|---|---|
>     | 30 años | 2238 € | 2918 € | +680 € |
>     | 45 años | 3778 € | 5680 € | +1902 € |
>     | 60 años | 6537 € | 9661 € | +3124 € |
>
>     Fumar a los 60 cuesta más de cuatro veces lo que a los 30. El modelo sin interacción daba 1774 € en todas las edades: cobraba de más a los fumadores jóvenes y de menos a los mayores.
> 3. **Ajuste.** El $R^2$ sube de 0.679 a 0.700 y el error típico baja de 1600 € a 1545 €.

![Gastos médicos frente a la edad, con las curvas del modelo con interacción: la de los fumadores crece más deprisa](img/interaccion.png)

### Por qué $\hat\beta_3 = -1764$ no significa que fumar ahorre dinero

El coeficiente del tabaco ha pasado de $+1774$ a $-1764$ al añadir la interacción. Leído por separado, diría que los fumadores gastan 1764 € menos, y eso es falso. Con una interacción, $\beta_3$ es la diferencia entre fumadores y no fumadores **cuando la otra variable vale 0**, es decir, a los 0 años. En los datos no hay ningún fumador menor de 19 años, así que es una extrapolación sin sentido: es solo el punto en el que la recta $-1764 + 81.5 \cdot \text{edad}$ corta el eje. La diferencia es positiva desde los 22 años, que es donde está toda la población de fumadores.

La regla general: **en un modelo con la interacción $X \times Z$, el coeficiente de $X$ es su efecto cuando $Z = 0$, y el de $Z$, su efecto cuando $X = 0$**. Si 0 no es un valor razonable, esos coeficientes no se interpretan solos. Una solución es **centrar** la variable: usar $\text{edad} - 40$ en lugar de la edad. El modelo es el mismo (mismas predicciones, mismo $R^2$, misma interacción de 81.5), pero el coeficiente del tabaco pasa a ser la diferencia a los 40 años, $-1764 + 81.5 \cdot 40 \approx 1495$ €, que sí tiene una lectura útil.

### Cuándo añadir una interacción

En un modelo con $p$ variables hay $p(p-1)/2$ interacciones posibles, y probarlas todas es la forma más rápida de encontrar alguna "significativa" por azar. Una interacción se añade cuando hay una razón para pensar que el efecto de una variable depende de otra: el daño del tabaco se acumula con la edad, la publicidad funciona mejor con un producto de calidad, un descuento atrae más a los clientes nuevos que a los habituales. Y hacen falta datos suficientes en cada grupo: en la [regresión múltiple](../06-regresion-lineal-multiple/modelo.md#interacciones-cuando-el-efecto-depende-de-otra-variable), con cinco viviendas en el centro, la interacción entre superficie y zona no salió significativa; aquí, con 1411 fumadores, se estima con mucha precisión.

> ⚠️ **Errores frecuentes**
>
> - **Interpretar $\beta_1$ en un modelo con $X^2$ como "el efecto de una unidad más de $X$".** Es la pendiente en $X = 0$. El efecto depende de $X$: $\beta_1 + \beta_2(2X + 1)$.
> - **Dar el mínimo o el máximo $X^*$ cuando cae fuera de los datos.** Ahí la parábola no describe nada.
> - **Interpretar el coeficiente de una variable que está en una interacción como si estuviera sola.** Es su efecto cuando la otra variable vale 0; si ese valor no tiene sentido, centra la variable.
> - **Incluir una interacción sin las variables que la forman** ($X \times Z$ sin $X$ o sin $Z$). Impone, sin motivo, que el efecto de $X$ sea cero cuando $Z = 0$. Las fórmulas de statsmodels con `edad * fumador` incluyen las dos variables y su producto.
> - **Usar `PolynomialFeatures` de grado alto por defecto.** Crea muchas columnas, algunas sin sentido, y con pocos datos el modelo sobreajusta.

## En Python

Los mismos datos que en la página anterior. En las fórmulas de statsmodels, `I(edad**2)` calcula el cuadrado (sin `I()`, el `**` tendría otro significado en la fórmula) y `edad:fumador` es el producto:

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.preprocessing import PolynomialFeatures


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

lineal = smf.ols("gastos ~ edad + fumador", data=df).fit()
cuadratico = smf.ols("gastos ~ edad + I(edad**2) + fumador", data=df).fit()
for nombre, m in [("lineal", lineal), ("cuadrático", cuadratico)]:
    print(f"{nombre}: R2 = {m.rsquared:.3f}, error típico = {np.sqrt(m.mse_resid):.0f} €")
```

```text
lineal: R2 = 0.527, error típico = 1941 €
cuadrático: R2 = 0.679, error típico = 1600 €
```

```python
print(cuadratico.params.round(2))
```

```text
Intercept       2876.67
edad            -118.25
I(edad ** 2)       3.06
fumador         1773.57
dtype: float64
```

```python
b1, b2 = cuadratico.params["edad"], cuadratico.params["I(edad ** 2)"]
print(f"Mínimo en edad = {-b1 / (2 * b2):.1f} años")
```

```text
Mínimo en edad = 19.4 años
```

```python
for x in [10, 30, 60]:
    print(f"De {x} a {x + 1} años: {b1 + b2 * (2 * x + 1):+.0f} €")
```

```text
De 10 a 11 años: -54 €
De 30 a 31 años: +68 €
De 60 a 61 años: +251 €
```

La interacción, la diferencia entre fumadores y no fumadores a varias edades y el mismo modelo con la edad centrada en 40:

```python
interaccion = smf.ols("gastos ~ edad + I(edad**2) + fumador + edad:fumador", data=df).fit()
print(pd.DataFrame({"coef": interaccion.params, "error est.": interaccion.bse}).round(2))
```

```text
                 coef  error est.
Intercept     2814.45       45.65
edad          -100.45        3.16
I(edad ** 2)     2.71        0.04
fumador      -1764.49      139.14
edad:fumador    81.48        3.03
```

```python
print(f"R2 = {interaccion.rsquared:.3f}, error típico = {np.sqrt(interaccion.mse_resid):.0f} €")
```

```text
R2 = 0.700, error típico = 1545 €
```

```python
edades = pd.DataFrame({"edad": [30, 30, 45, 45, 60, 60], "fumador": [0, 1, 0, 1, 0, 1]})
edades["prediccion"] = interaccion.predict(edades).round(0)
print(edades.pivot(index="edad", columns="fumador", values="prediccion"))
```

```text
fumador       0       1
edad                   
30       2238.0  2918.0
45       3778.0  5680.0
60       6537.0  9661.0
```

```python
df["edad40"] = df["edad"] - 40
centrado = smf.ols("gastos ~ edad40 + I(edad40**2) + fumador + edad40:fumador", data=df).fit()
print(centrado.params.round(2))
```

```text
Intercept         3129.40
edad40             116.20
I(edad40 ** 2)       2.71
fumador           1494.69
edad40:fumador      81.48
dtype: float64
```

Las columnas que crea `PolynomialFeatures` con las cinco variables:

```python
X = pd.get_dummies(df[["edad", "imc", "fumador", "sexo", "region"]], columns=["sexo", "region"], drop_first=True).astype(float)
poly = PolynomialFeatures(degree=2, include_bias=False).fit(X)
print(poly.get_feature_names_out().tolist())
```

```text
['edad', 'imc', 'fumador', 'sexo_M', 'region_Sur', 'edad^2', 'edad imc', 'edad fumador', 'edad sexo_M', 'edad region_Sur', 'imc^2', 'imc fumador', 'imc sexo_M', 'imc region_Sur', 'fumador^2', 'fumador sexo_M', 'fumador region_Sur', 'sexo_M^2', 'sexo_M region_Sur', 'region_Sur^2']
```

```python
for grado in range(1, 6):
    print(f"Grado {grado}: {PolynomialFeatures(degree=grado, include_bias=False).fit(X).n_output_features_} columnas")
```

```text
Grado 1: 5 columnas
Grado 2: 20 columnas
Grado 3: 55 columnas
Grado 4: 125 columnas
Grado 5: 251 columnas
```

> ✅ **Lo esencial**
>
> - Añadir $X^2$ permite una curva con un mínimo ($\beta_2 > 0$) o un máximo ($\beta_2 < 0$) en $X^* = -\beta_1/(2\beta_2)$. El efecto de una unidad más de $X$ es $\beta_1 + \beta_2(2X+1)$: depende de $X$, y $\beta_1$ y $\beta_2$ no se interpretan por separado.
> - Con los gastos médicos, $\text{edad}^2$ sube el $R^2$ de 0.527 a 0.679; el gasto mínimo está hacia los 19 años y un año más cuesta −54 € a los 10, +68 € a los 30 y +252 € a los 60.
> - Una interacción $X \times Z$ deja que el efecto de $X$ dependa de $Z$. En los fumadores, cada año de edad cuesta 81.5 € más: la diferencia por fumar pasa de 680 € a los 30 años a 3124 € a los 60.
> - En un modelo con interacción, el coeficiente de cada variable es su efecto cuando la otra vale 0. Si ese valor no tiene sentido, no se interpreta solo; centrar la variable lo arregla.
> - `PolynomialFeatures` crea todos los cuadrados y productos, pero las columnas crecen muy deprisa con el grado. Para un modelo que hay que explicar, elige a mano los términos que tienen una razón de ser.

## Ejercicios

**1.** Una tienda online estima $\widehat{\text{ventas}} = 20 + 8 \cdot \text{publicidad} - 0.4 \cdot \text{publicidad}^2$, con ventas y publicidad en miles de €. ¿La curva tiene un mínimo o un máximo? ¿En qué inversión? ¿Cuánto suben las ventas al pasar de 2 a 3 mil € de publicidad, y de 8 a 9?

<details>
<summary>✅ <b>Solución</b></summary>

$\beta_2 = -0.4 < 0$: la parábola se abre hacia abajo y tiene un máximo en $X^* = -8 / (2 \cdot (-0.4)) = 10$ mil € de publicidad. De 2 a 3: $8 - 0.4 \cdot (2 \cdot 2 + 1) = 8 - 2 = 6$ mil €. De 8 a 9: $8 - 0.4 \cdot 17 = 8 - 6.8 = 1.2$ mil €. Cada mil euros de publicidad rinde menos que el anterior (rendimientos decrecientes), y a partir de 10 mil € las ventas previstas bajarían. Antes de creer esa bajada, habría que comprobar que hay datos con inversiones por encima de 10 mil €.

</details>

**2.** Al añadir el IMC y su cuadrado al modelo de gastos, los coeficientes son $-180.7$ para el IMC y $3.713$ para $\text{IMC}^2$. ¿Con qué IMC es mínimo el gasto? ¿Cuánto cambia el gasto por un punto más de IMC a partir de 18, de 24 y de 30? ¿Tiene sentido con lo que se sabe del peso y la salud?

<details>
<summary>✅ <b>Solución</b></summary>

El mínimo está en $\text{IMC}^* = -(-180.7)/(2 \cdot 3.713) = 24.3$. Un punto más de IMC cambia el gasto en $-180.7 + 3.713(2X + 1)$: a partir de 18, $-180.7 + 3.713 \cdot 37 = -43$ €; a partir de 24, $-180.7 + 3.713 \cdot 49 \approx +1$ €; a partir de 30, $-180.7 + 3.713 \cdot 61 = +46$ €. El gasto es mínimo en el peso normal (un IMC de 18.5 a 25) y sube tanto con el bajo peso como con la obesidad, lo que encaja con lo que se sabe del riesgo para la salud.

</details>

**3.** Con los mismos datos, ¿cuántas columnas crea `PolynomialFeatures(degree=2, include_bias=False)` si el modelo tiene 10 variables? ¿Y con 3? ¿Por qué el cuadrado de una variable 0/1 no aporta nada?

<details>
<summary>✅ <b>Solución</b></summary>

Con $p$ variables, el grado 2 da $p$ columnas originales, $p$ cuadrados y $p(p-1)/2$ productos de pares. Con 10: $10 + 10 + 45 = 65$. Con 3: $3 + 3 + 3 = 9$. El cuadrado de una variable que solo vale 0 o 1 es ella misma ($0^2 = 0$, $1^2 = 1$): es una columna repetida, que crea colinealidad perfecta y no añade información.

</details>

**4.** En el modelo con interacción, $\widehat{\text{gastos}} = 2814 - 100.4 \cdot \text{edad} + 2.71 \cdot \text{edad}^2 - 1764 \cdot \text{fumador} + 81.5 \cdot (\text{edad} \times \text{fumador})$, calcula la diferencia de gasto prevista entre un fumador y un no fumador de 50 años. ¿A partir de qué edad es positiva la diferencia? Un compañero concluye del coeficiente $-1764$ que fumar reduce el gasto. ¿Qué le dirías?

<details>
<summary>✅ <b>Solución</b></summary>

A los 50 años, la diferencia es $-1764 + 81.5 \cdot 50 = -1764 + 4075 = 2311$ €. Es positiva cuando $81.5 \cdot \text{edad} > 1764$, es decir, a partir de $1764 / 81.5 \approx 21.6$ años. El coeficiente $-1764$ es la diferencia a los 0 años, una edad en la que no hay fumadores: es una extrapolación sin sentido, el punto donde la recta de diferencias corta el eje. En toda la población de fumadores (19 años o más) la diferencia es prácticamente siempre positiva, y crece con la edad.

</details>

**5.** Si en el modelo anterior se sustituye la edad por $\text{edad} - 40$, ¿cambian las predicciones? ¿Cuánto valdrá el coeficiente del tabaco y qué significa? ¿Y el de la interacción?

<details>
<summary>✅ <b>Solución</b></summary>

Las predicciones no cambian: es el mismo modelo con la edad medida desde otro origen (y el mismo $R^2$, 0.700). El coeficiente del tabaco pasa a ser la diferencia entre fumadores y no fumadores cuando $\text{edad} - 40 = 0$, es decir, a los 40 años: $-1764 + 81.5 \cdot 40 \approx 1495$ €. El de la interacción no cambia (81.5): la diferencia de pendientes no depende de dónde se ponga el origen.

</details>

**6.** Un analista ajusta `gastos ~ edad + edad:fumador`, sin la variable `fumador` sola, "porque el tabaco solo importa a través de la edad". ¿Qué está suponiendo el modelo? ¿Por qué es mejor incluir también `fumador`?

<details>
<summary>✅ <b>Solución</b></summary>

Sin `fumador`, la diferencia entre fumadores y no fumadores es $\beta \cdot \text{edad}$: el modelo impone que sea exactamente cero a los 0 años y que crezca en proporción a la edad. Es una restricción que no sale de los datos sino de cómo se escribió el modelo, y si no se cumple sesga la estimación de la interacción. Incluyendo `fumador` (por ejemplo con `edad * fumador`, que añade las dos variables y su producto), los datos deciden tanto el nivel como la pendiente de la diferencia; si la restricción fuera cierta, el coeficiente de `fumador` saldría cercano a cero.

</details>

[← Por qué crear variables nuevas](variables-nuevas.md) [Siguiente: Logaritmos →](logaritmos.md)
