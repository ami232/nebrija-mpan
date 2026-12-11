# 8.5 Sobreajuste

> Versión web, con demos interactivas: <https://alberpro.com/nebrija-mpan/topics/08-feature-engineering/sobreajuste/>

> ℹ️ **Antes de empezar**
>
> Esta página usa el caso de los gastos médicos de [Por qué crear variables nuevas](variables-nuevas.md) y los polinomios de [Polinomios e interacciones](polinomios-interacciones.md). También parte de la idea de entrenamiento y prueba de [selección de variables](../06-regresion-lineal-multiple/seleccion.md#evaluar-fuera-de-la-muestra-entrenamiento-y-prueba).

## Cada transformación es un coeficiente más

Las páginas anteriores de este tema han ido añadiendo columnas al modelo de los gastos médicos: el cuadrado de la edad, la interacción entre la edad y el tabaco, los tramos, los logaritmos. Cada vez el $R^2$ subía y el error bajaba. La pregunta incómoda es si el modelo predice mejor o solo **describe mejor los datos que ya tiene**. A la aseguradora no le interesa acertar los gastos de los 10 000 pacientes que ya conoce, sino los de los clientes que lleguen el año que viene.

Las dos cosas no son lo mismo, y la razón es sencilla. Al añadir una columna a una regresión por mínimos cuadrados, el error en los datos del ajuste **nunca sube**: en el peor caso, el modelo puede poner a cero el coeficiente nuevo y quedarse como estaba, y si encuentra un valor distinto de cero que reduzca la suma de cuadrados de los residuos, lo usa. Lo encuentra casi siempre, aunque la columna no tenga nada que ver con los gastos, porque en una muestra finita cualquier columna está algo correlacionada con el ruido. Con muchas columnas y pocos datos, el modelo acaba ajustando el ruido de la muestra en lugar de la relación general.

## Infraajuste y sobreajuste

Hay dos maneras de equivocarse al elegir la complejidad de un modelo.

> 📘 **Definición: infraajuste y sobreajuste**
>
> - Un modelo tiene **infraajuste** (*underfitting*) cuando es demasiado simple para la relación que hay en los datos. Se equivoca mucho con los datos del ajuste y con los datos nuevos, y por una cantidad parecida.
> - Un modelo tiene **sobreajuste** (*overfitting*) cuando se adapta a las particularidades de la muestra, incluido su ruido, en lugar de a la relación general. Se equivoca poco con los datos del ajuste y mucho más con los datos nuevos.

La recta de los gastos médicos frente a la edad es un ejemplo de infraajuste: los residuos dibujaban una U porque al modelo le faltaba la curva, y ese error se repite con cualquier paciente, conocido o nuevo. El sobreajuste es el problema contrario y es más traicionero, porque los números del ajuste ($R^2$, error de los residuos) mejoran justo cuando el modelo empeora.

## Cómo se detecta: entrenamiento y prueba

Para saber cuánto se equivocará un modelo con datos nuevos hay que medirlo con datos que no ha visto. Se parten los datos al azar en un **conjunto de entrenamiento**, con el que se estiman los coeficientes, y un **conjunto de prueba**, que se aparta y solo se usa para medir el error. La medida habitual es la RMSE (*root mean squared error*, raíz del error cuadrático medio):

$$\text{RMSE} = \sqrt{\frac{1}{m} \sum_{i=1}^{m} (y_i - \hat{y}_i)^2},$$

donde $m$ es el número de observaciones del conjunto en el que se mide, $y_i$ el valor real y $\hat{y}_i$ la predicción. Está en las unidades de $Y$, euros en este caso, y se lee como el error típico de una predicción. Calculada con el entrenamiento mide el error **dentro de la muestra**; con la prueba, el error **fuera de la muestra**, que es la estimación honesta.

La lectura de las dos cifras juntas es la herramienta de diagnóstico:

| RMSE de entrenamiento | RMSE de prueba | Diagnóstico |
|---|---|---|
| alto | alto, parecido | infraajuste: falta complejidad (una curva, una variable, una interacción) |
| bajo | bajo, parecido | el modelo generaliza |
| bajo | mucho más alto | sobreajuste: sobra complejidad para los datos disponibles |

El error de prueba casi siempre es algo mayor que el de entrenamiento; lo que avisa del sobreajuste es una **diferencia grande** y, sobre todo, que el error de prueba **suba** al añadir complejidad.

## El experimento: polinomios de grado 1 a 5

Para ver el sobreajuste usamos los 10 000 pacientes simulados con sus cinco variables (edad, IMC, que es el índice de masa corporal, fumador, sexo y región) y les aplicamos `PolynomialFeatures` de grado 1 a 5, que añade los cuadrados, los cubos y todos los productos entre variables hasta ese grado. El número de columnas crece muy deprisa: 5 con grado 1, 20 con grado 2, 55 con grado 3, 125 con grado 4 y 251 con grado 5.

Repetimos el experimento con dos tamaños de entrenamiento. En el primero, el modelo aprende con 8000 pacientes y se evalúa con los 2000 restantes. En el segundo, solo con 150 pacientes elegidos al azar, y se evalúa con los 9850 restantes, como le pasaría a una aseguradora pequeña o a un producto nuevo con pocos clientes.

> ✏️ **Ejemplo resuelto: el error de prueba con 150 y con 8000 pacientes**
>
> Los resultados (el código está en la sección "En Python"):
>
> | Grado | Columnas | RMSE entrenamiento (150) | RMSE prueba (150) | RMSE entrenamiento (8000) | RMSE prueba (8000) |
> |---|---|---|---|---|---|
> | 1 | 5 | 1896 € | 1958 € | 1932 € | 1929 € |
> | 2 | 20 | 1477 € | **1578 €** | 1519 € | 1537 € |
> | 3 | 55 | 1368 € | 1714 € | 1497 € | 1507 € |
> | 4 | 125 | 1319 € | 1962 € | 1490 € | **1500 €** |
> | 5 | 251 | 1250 € | 2887 € | 1486 € | 1504 € |
>
> ![Error de entrenamiento y de prueba con 150 pacientes de entrenamiento](img/sobreajuste.png)
>
> 1. **El error de entrenamiento baja siempre**, en las dos columnas: de 1896 € a 1250 € con 150 pacientes, de 1932 € a 1486 € con 8000. Es lo que se esperaba: cada grado añade columnas, y una columna más nunca empeora el ajuste.
> 2. **Con 150 pacientes, el error de prueba dibuja una U.** El grado 1 tiene infraajuste (1958 €: le falta la curva de la edad). El grado 2 es el mejor (1578 €). A partir de ahí el error de prueba sube, y con grado 5 llega a 2887 €, peor que la recta. El grado 5 es el modelo que mejor ajusta los 150 pacientes y el que peor predice a los demás.
> 3. **Con 8000 pacientes no hay sobreajuste apreciable.** El error de prueba baja hasta el grado 4 (1500 €) y el grado 5 queda prácticamente igual (1504 €). La distancia entre entrenamiento y prueba no llega a 20 € en ningún grado.

La diferencia entre los dos casos no está en el modelo, que es el mismo, sino en **cuántos datos hay para cada coeficiente**. El grado 5 tiene 251 columnas, pero muchas se repiten: el cuadrado de una variable que vale 0 o 1 es ella misma ($\text{fumador}^2 = \text{fumador}$), y lo mismo pasa con sus cubos y sus productos. Con los 150 pacientes quedan 87 columnas linealmente independientes, contando la constante, es decir, menos de dos pacientes por coeficiente. Con tan pocos datos por coeficiente, los mínimos cuadrados encuentran combinaciones de potencias de la edad y del IMC que pasan cerca de los gastos concretos de esos 150 pacientes, ruido incluido, y que no tienen nada que ver con los gastos de otros pacientes. Con 8000 pacientes, cada coeficiente se estima con decenas de observaciones; el ruido de unos pacientes se compensa con el de otros, y las columnas que no aportan nada reciben coeficientes pequeños.

La conclusión práctica es que **la complejidad adecuada depende de los datos disponibles**. No hay un grado "correcto" en abstracto: con 150 pacientes conviene el grado 2, y con 8000 se puede ir más lejos, aunque la mejora del grado 3 en adelante es pequeña (de 1537 € a 1500 €) y se paga con un modelo mucho más difícil de interpretar.

## Las transformaciones se aprenden solo con el entrenamiento

El conjunto de prueba solo es una estimación honesta si el modelo no ha aprendido **nada** de él. Eso incluye los coeficientes, pero también todo lo que se calcula con los datos al preparar las columnas. Algunos ejemplos:

- Unos **tramos por cuantiles** (por ejemplo, cuatro tramos de edad con el mismo número de pacientes) usan los cuartiles de la edad.
- **Estandarizar** una variable (restarle la media y dividir por la desviación típica) usa su media y su desviación típica.
- Las **dummies** usan la lista de categorías que aparecen en los datos.

Todo eso se calcula con el conjunto de entrenamiento y se aplica, sin recalcularlo, al de prueba y a los datos nuevos. En scikit-learn, las transformaciones tienen dos métodos para ello: `fit_transform` aprende lo necesario de los datos y los transforma, y `transform` aplica lo ya aprendido. Por eso se usa `fit_transform(X_train)` y después `transform(X_test)`, nunca `fit_transform` sobre la prueba ni sobre todos los datos antes de partirlos. Si los cuantiles o la media se calculan con todos los datos, una parte de la información de la prueba se cuela en el modelo (se llama **fuga de datos**, *data leakage*) y el error de prueba sale más optimista de lo que será con clientes nuevos. Hay transformaciones que no aprenden nada de los datos, como el logaritmo o los cuadrados, y que dan lo mismo de una forma o de otra; aun así conviene seguir siempre la misma regla.

Hay una segunda forma de contaminar la prueba, más sutil: **usarla para elegir**. Si se prueban 50 combinaciones de transformaciones y se elige la que da menor error de prueba, ese error ya no es una estimación honesta, porque la elección se ha adaptado a esos datos de prueba concretos, igual que los coeficientes se adaptan a los de entrenamiento. Lo correcto es elegir con otros datos y usar la prueba una sola vez, al final, para el modelo elegido. Hay dos formas habituales de hacerlo. La primera es partir los datos en tres: entrenamiento, **validación** (para elegir el grado o las transformaciones) y prueba. La segunda, mejor con pocos datos, es la **validación cruzada**: se parte el entrenamiento en, por ejemplo, cinco trozos; se ajusta el modelo cinco veces, dejando fuera cada vez un trozo distinto para medir el error, y se promedian los cinco errores. Así cada observación sirve para ajustar y para evaluar, y la prueba queda intacta.

> ⚠️ **Errores frecuentes**
>
> - **Elegir el modelo por su $R^2$ o su error de entrenamiento.** Siempre mejoran al añadir columnas. Para comparar modelos de distinta complejidad, usa el error en datos que el modelo no ha visto.
> - **Concluir que un grado alto "funciona" porque funcionó con muchos datos.** El mismo modelo que generaliza con 8000 pacientes sobreajusta con 150.
> - **Transformar antes de partir los datos**: calcular cuantiles, medias o categorías con todos los datos. El error de prueba sale optimista.
> - **Usar `fit_transform` también con la prueba.** Las columnas de la prueba se calculan con lo aprendido en el entrenamiento: `transform`.
> - **Probar muchos modelos contra el conjunto de prueba** y presentar el mejor error como si fuera honesto. Elige con validación o validación cruzada, y usa la prueba una vez.
> - **Tomar una diferencia pequeña entre entrenamiento y prueba como sobreajuste.** El error de prueba casi siempre es algo mayor; lo que importa es que suba al añadir complejidad.

## En Python

Los datos son los mismos 10 000 pacientes simulados del notebook de ejercicios. El bucle ajusta los polinomios de grado 1 a 5 con los dos tamaños de entrenamiento; fíjate en `fit_transform` con el entrenamiento y `transform` con la prueba:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import PolynomialFeatures


def gastos_medicos():
    """Los gastos médicos simulados del notebook de ejercicios (semilla 42)."""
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
X = pd.get_dummies(df[["edad", "sexo", "imc", "fumador", "region"]],
                   columns=["sexo", "region"], drop_first=True).astype(float)
y = df["gastos"]


def rmse(real, predicho):
    return np.sqrt(mean_squared_error(real, predicho))


filas = []
for n_train in [150, 8000]:
    X_train, X_test, y_train, y_test = train_test_split(X, y, train_size=n_train, random_state=42)
    for grado in range(1, 6):
        poly = PolynomialFeatures(degree=grado, include_bias=False)
        A_train = poly.fit_transform(X_train)   # aprende qué columnas crear
        A_test = poly.transform(X_test)         # crea las mismas columnas en la prueba
        modelo = LinearRegression().fit(A_train, y_train)
        filas.append({
            "entrenamiento": n_train,
            "grado": grado,
            "columnas": A_train.shape[1],
            "RMSE entrenamiento": rmse(y_train, modelo.predict(A_train)),
            "RMSE prueba": rmse(y_test, modelo.predict(A_test)),
        })

tabla = pd.DataFrame(filas).round(0)
print(tabla.to_string(index=False))
```

```text
 entrenamiento  grado  columnas  RMSE entrenamiento  RMSE prueba
           150      1         5              1896.0       1958.0
           150      2        20              1477.0       1578.0
           150      3        55              1368.0       1714.0
           150      4       125              1319.0       1962.0
           150      5       251              1250.0       2887.0
          8000      1         5              1932.0       1929.0
          8000      2        20              1519.0       1537.0
          8000      3        55              1497.0       1507.0
          8000      4       125              1490.0       1500.0
          8000      5       251              1486.0       1504.0
```

El gráfico del caso con 150 pacientes:

```python
t = tabla[tabla["entrenamiento"] == 150]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(t["grado"], t["RMSE entrenamiento"], marker="o", lw=2.5, label="Entrenamiento (150 pacientes)")
ax.plot(t["grado"], t["RMSE prueba"], marker="o", lw=2.5, color="#c8102e", label="Prueba (9850 pacientes)")
ax.set_xticks(range(1, 6))
ax.set_xlabel("Grado del polinomio")
ax.set_ylabel("RMSE (€)")
ax.legend()
plt.show()
```

![Figura generada por el código](img/resultados/sobreajuste-1.svg)

Por qué el grado 5 tiene 251 columnas pero muchas menos "de verdad": el rango de la matriz cuenta cuántas columnas son linealmente independientes (la constante incluida):

```python
X_train, X_test, y_train, y_test = train_test_split(X, y, train_size=150, random_state=42)
for grado in [2, 5]:
    A = PolynomialFeatures(degree=grado, include_bias=False).fit_transform(X_train)
    rango = np.linalg.matrix_rank(np.column_stack([np.ones(len(A)), A]))
    print(f"Grado {grado}: {A.shape[1]} columnas, {rango} independientes (con la constante), {len(A)} pacientes")
```

```text
Grado 2: 20 columnas, 18 independientes (con la constante), 150 pacientes
Grado 5: 251 columnas, 87 independientes (con la constante), 150 pacientes
```

Validación cruzada con 5 trozos para elegir el grado usando solo los 150 pacientes de entrenamiento (`cross_val_score` devuelve el error con signo negativo, porque scikit-learn siempre maximiza):

```python
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

for grado in range(1, 6):
    modelo = make_pipeline(PolynomialFeatures(degree=grado, include_bias=False), LinearRegression())
    errores = -cross_val_score(modelo, X_train, y_train, cv=5, scoring="neg_root_mean_squared_error")
    print(f"Grado {grado}: RMSE de validación cruzada = {errores.mean():.0f} €")
```

```text
Grado 1: RMSE de validación cruzada = 1999 €
Grado 2: RMSE de validación cruzada = 1766 €
Grado 3: RMSE de validación cruzada = 2058 €
Grado 4: RMSE de validación cruzada = 2625 €
Grado 5: RMSE de validación cruzada = 3054 €
```

La validación cruzada elige el grado 2 sin mirar la prueba, el mismo que daba el menor error de prueba. Sus errores son algo mayores que los de la prueba porque cada ajuste usa solo 120 de los 150 pacientes. El *pipeline* (`make_pipeline`) encadena la transformación y la regresión, de modo que en cada uno de los cinco ajustes `PolynomialFeatures` aprende solo de los trozos de entrenamiento: la regla de esta página se cumple sola.

> ✅ **Lo esencial**
>
> - Añadir una columna a una regresión nunca empeora el error de entrenamiento, aunque la columna no tenga relación con $Y$. Por eso el $R^2$ y el error de entrenamiento no sirven para elegir la complejidad.
> - Infraajuste: error alto dentro y fuera de la muestra. Sobreajuste: error bajo dentro y alto fuera, y error de prueba que sube al añadir complejidad.
> - Con 150 pacientes, el polinomio de grado 2 predice mejor (1578 €) y el de grado 5 peor que la recta (2887 €); con 8000, los grados 3 a 5 predicen casi igual. La complejidad adecuada depende de cuántos datos hay por coeficiente.
> - Todo lo que una transformación aprende de los datos (cuantiles, medias, categorías) se aprende con el entrenamiento: `fit_transform` en entrenamiento, `transform` en prueba.
> - El conjunto de prueba se usa una vez, al final. Para elegir entre modelos se usa un conjunto de validación o la validación cruzada.

## Ejercicios

**1.** Un analista compara tres modelos de ventas mensuales (miles de €):

| Modelo | RMSE entrenamiento | RMSE prueba |
|---|---|---|
| A | 41.2 | 42.0 |
| B | 18.5 | 19.6 |
| C | 6.3 | 27.9 |

Diagnostica cada modelo y di cuál elegirías.

<details>
<summary>✅ <b>Solución</b></summary>

- **A:** error alto en entrenamiento y en prueba, y parecido: **infraajuste**. Le falta algo (una variable, una curva, una interacción).
- **B:** error bajo y parecido en los dos conjuntos (19.6 frente a 18.5): **generaliza bien**.
- **C:** el menor error de entrenamiento, pero en prueba se equivoca más que B (27.9 frente a 19.6) y la distancia entre los dos errores es enorme: **sobreajuste**.

Elegiría B, que es el que mejor predice datos nuevos. El modelo C es el típico error de elegir por el ajuste: es el mejor con los datos que ya conoce y el peor de los dos buenos con los nuevos.

</details>

**2.** Explica por qué, en una regresión por mínimos cuadrados, añadir una columna de números aleatorios no puede aumentar la suma de cuadrados de los residuos en los datos del ajuste. ¿Y en los datos de prueba?

<details>
<summary>✅ <b>Solución</b></summary>

Los mínimos cuadrados eligen los coeficientes que hacen mínima la suma de cuadrados de los residuos. El modelo con la columna nueva puede elegir un coeficiente 0 para ella y reproducir exactamente el modelo anterior, con la misma suma de cuadrados. Como elige el mínimo entre todas las opciones, incluida esa, su suma de cuadrados es igual o menor. En la práctica es casi siempre menor, porque en una muestra finita los números aleatorios tienen alguna correlación, por pequeña que sea, con los residuos, y el modelo la aprovecha.

En los datos de prueba no hay ninguna garantía: el coeficiente se ha ajustado a una correlación casual de la muestra de entrenamiento, que no se repite en la de prueba. Lo habitual es que el error de prueba suba un poco.

</details>

**3.** Con 5 variables, `PolynomialFeatures(degree=2, include_bias=False)` crea 20 columnas. Descompón ese número. ¿Cuántas crearía con 3 variables? ¿Y con 10?

<details>
<summary>✅ <b>Solución</b></summary>

Con 5 variables, grado 2: las 5 variables, sus 5 cuadrados y los productos de cada par de variables distintas, que son $\binom{5}{2} = 10$. Total, $5 + 5 + 10 = 20$.

Con 3 variables: $3 + 3 + \binom{3}{2} = 3 + 3 + 3 = 9$. Con 10 variables: $10 + 10 + \binom{10}{2} = 10 + 10 + 45 = 65$. El número de productos crece con el cuadrado del número de variables, y con grados más altos todavía más deprisa: por eso un polinomio de grado alto necesita muchos datos.

</details>

**4.** En el experimento de esta página, el polinomio de grado 5 tiene 251 columnas, pero con los 150 pacientes de entrenamiento solo 87 son linealmente independientes (contando la constante). ¿De dónde salen las repetidas? ¿Por qué con 8000 pacientes el grado 5 no sobreajusta?

<details>
<summary>✅ <b>Solución</b></summary>

Tres de las cinco variables valen 0 o 1 (fumador, sexo y región). Para una variable así, $x^2 = x^3 = x$, y lo mismo con los productos: $\text{fumador}^2 \times \text{edad} = \text{fumador} \times \text{edad}$. Muchas de las 251 columnas son copias exactas de otras. (Además, en la muestra no hay fumadores menores de 19 años, así que algunas combinaciones apenas aportan información.)

Con 87 coeficientes efectivos y 150 pacientes hay menos de dos pacientes por coeficiente: el modelo tiene libertad para ajustar el ruido de esos 150 pacientes. Con 8000 pacientes hay casi cien por coeficiente; el ruido de unos se compensa con el de otros y los coeficientes se estiman con precisión. Por eso el error de prueba del grado 5 (1504 €) es casi igual al del grado 4 (1500 €).

</details>

**5.** Una compañera quiere crear cuatro tramos de IMC con el mismo número de pacientes en cada uno. Calcula los cuartiles del IMC con los 10 000 pacientes, crea los tramos, parte los datos en entrenamiento y prueba, y ajusta el modelo. ¿Qué está mal? ¿Cómo lo harías?

<details>
<summary>✅ <b>Solución</b></summary>

Los cuartiles se han calculado con todos los pacientes, incluidos los que después van a la prueba. El modelo ha aprendido algo de los datos de prueba antes de evaluarse con ellos: es una fuga de datos, y el error de prueba sale optimista. Con 10 000 pacientes la diferencia será pequeña, pero con pocos datos puede no serlo, y la regla es la misma.

Lo correcto es partir primero, calcular los cuartiles solo con el entrenamiento y usar esos mismos cortes para crear los tramos de la prueba (y de los clientes nuevos). En scikit-learn, `KBinsDiscretizer(strategy="quantile")` hace exactamente eso con `fit_transform(X_train)` y `transform(X_test)`.

</details>

**6.** Un equipo prueba 40 combinaciones de transformaciones (polinomios, logaritmos, tramos, interacciones), mide el error de cada una en el conjunto de prueba y presenta a dirección el mejor, 1490 €, como "el error que tendremos con clientes nuevos". ¿Por qué es probable que el error real sea mayor? ¿Qué deberían haber hecho?

<details>
<summary>✅ <b>Solución</b></summary>

Al elegir el mejor de 40 errores de prueba, se elige en parte por suerte: algún modelo habrá acertado más de lo normal con esos pacientes concretos de la prueba. El mínimo de 40 estimaciones con ruido es sistemáticamente menor que el error real del modelo elegido. El conjunto de prueba ha dejado de ser independiente de la elección: se ha sobreajustado la elección a él.

Deberían haber elegido la combinación con un conjunto de validación separado o, mejor, con validación cruzada dentro del entrenamiento, y después medir **una sola vez** el error del modelo elegido en el conjunto de prueba. Esa cifra sí es una estimación honesta para presentar.

</details>

[← Tramos](tramos.md) [Siguiente: Práctica guiada →](practica.md)
