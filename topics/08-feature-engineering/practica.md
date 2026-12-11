# 8.6 Práctica guiada: transformaciones con los gastos médicos

> Versión web, con demos interactivas: <https://alberpro.com/nebrija-mpan/topics/08-feature-engineering/practica/>

Esta práctica aplica el tema a un caso completo: predecir el gasto médico anual de los clientes de una aseguradora a partir de su edad, su sexo, su IMC (índice de masa corporal), si fuman y su región. Se parte de un modelo lineal sin transformaciones y se prueban, una a una, las herramientas del tema: logaritmos, polinomios y tramos. Al final se repite la comparación con un conjunto de prueba, para distinguir los modelos que predicen mejor de los que solo ajustan mejor.

**Cómo trabajar.** Abre el notebook y resuelve cada paso **antes** de desplegar el resultado. Los resultados están para que compruebes los tuyos, no para leerlos sin intentarlo.

**Ejercicios: transformaciones** &nbsp; [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ami232/nebrija-mpan/blob/main/topics/08-feature-engineering/exercises.ipynb) &nbsp; [descargar .ipynb](exercises.ipynb)

> 💡 **Antes de empezar**
>
> - En Colab, haz *Archivo → Guardar una copia en Drive* para no perder tus cambios.
> - Los datos se simulan con una semilla fija (`np.random.seed(42)`) en la celda que genera el conjunto. Ejecuta las celdas **en orden** desde el principio: si vuelves a ejecutar solo la celda que genera los datos, la semilla ya ha avanzado y obtendrás otros pacientes y otros números.
> - Ten a mano [por qué crear variables nuevas](variables-nuevas.md), [polinomios e interacciones](polinomios-interacciones.md), [logaritmos](logaritmos.md), [tramos](tramos.md) y [sobreajuste](sobreajuste.md).

## Los datos

El notebook genera 10 000 pacientes con su edad (0 a 69 años), sexo, IMC, si fuman (solo puede fumar quien tiene más de 18 años), región (Norte o Sur) y gasto médico anual en euros. Como los datos son simulados, sabemos cómo se generaron: el gasto crece con la edad cada vez más deprisa (hay un término $(\text{edad} - 20)^2$), los niños pequeños tienen gastos más variables, el IMC solo pesa mucho por encima de 30, el tabaco añade un gasto que crece con la edad, hay un gasto de maternidad en algunas mujeres de 17 a 45 años, y el ruido es algo mayor en el Norte. Ningún modelo lineal con las variables tal cual puede recoger todo eso: es un caso pensado para transformar.

## Paso 1. Explorar los datos

Ejecuta las celdas de la sección 1 y las de la sección 2 (gráficos). Con `describe()` y los gráficos, responde: ¿cuál es el gasto medio y el mediano? ¿Qué dice su diferencia sobre la forma de la distribución? ¿Qué porcentaje de pacientes fuma? ¿Cómo es la relación entre la edad y el gasto, y en qué se diferencian fumadores y no fumadores?

<details>
<summary>💡 <b>Pista</b></summary>

La media de `fumador` es la proporción de fumadores. Para la forma de la relación, mira el gráfico de edad frente a gastos: ¿los puntos siguen una recta? ¿Qué pasa con la nube de los fumadores a medida que aumenta la edad?

</details>

<details>
<summary>✅ <b>Resultado</b></summary>

- El gasto medio es de 3933 € y el mediano de 3368 €, con un mínimo de 100 € y un máximo de 19 235 €. La media está por encima de la mediana: la distribución es **asimétrica a la derecha**, con unos pocos pacientes de gasto muy alto (el histograma lo confirma).
- Fuma el 14.1 % de los pacientes, y ninguno de 18 años o menos.
- El gasto **no crece en línea recta** con la edad: es bajo y bastante disperso en la infancia, mínimo hacia los 20 años y crece cada vez más deprisa a partir de ahí. Los fumadores gastan más, y la distancia con los no fumadores **aumenta con la edad**: a los 25 años casi no se distinguen, a los 60 la nube roja está claramente por encima. Eso último es una pista de una interacción.
- Entre hombres y mujeres casi no hay diferencias en la nube de puntos. El gasto de maternidad afecta a pocas mujeres y apenas se ve.

</details>

## Paso 2. El modelo base

Ejecuta la sección 3. El notebook convierte el sexo y la región en dummies (`sexo_M` y `region_Sur`) y ajusta una regresión lineal con las cinco variables. Anota el $R^2$, la RMSE (*root mean squared error*, raíz del error cuadrático medio) y la MAE (*mean absolute error*, error absoluto medio), e interpreta los coeficientes de la edad y de fumador. Después mira el gráfico de residuos: ¿hay algún patrón?

<details>
<summary>💡 <b>Pista</b></summary>

La RMSE eleva los errores al cuadrado antes de promediarlos, así que pesa más los errores grandes; la MAE promedia los errores en valor absoluto. Las dos están en euros. Para los residuos, fíjate en si su media es cero en todo el rango de valores predichos o solo en promedio; el gráfico de predicciones frente a la edad también ayuda.

</details>

<details>
<summary>✅ <b>Resultado</b></summary>

$R^2 = 0.5317$, RMSE = 1931.10 € y MAE = 1460.70 €. El modelo explica algo más de la mitad de la variabilidad del gasto, y una predicción típica se equivoca en unos 1500–1900 €.

| Variable | Coeficiente |
|---|---|
| edad | 94.34 |
| sexo_M | −104.51 |
| region_Sur | −7.46 |
| imc | 30.50 |
| fumador | 1382.31 |
| intercepto | −323.22 |

- **Edad:** a igualdad de las demás variables, cada año más se asocia con 94 € más de gasto anual, el mismo aumento a los 10 años que a los 60.
- **Fumador:** a igual edad, sexo, IMC y región, un fumador gasta en promedio 1382 € más, la misma diferencia a cualquier edad.

Los residuos tienen un patrón claro: el modelo se queda corto con los niños y con los mayores y se pasa en las edades intermedias. Es la U de [por qué crear variables nuevas](variables-nuevas.md): la recta no puede seguir la curva de la edad. Las predicciones frente a la edad forman una banda recta que corta la nube curva de los datos.

</details>

## Paso 3. Logaritmos de la edad y del IMC

Ejecuta la sección 4.1. El notebook añade dos columnas, `edad_log` $= \log(1 + \text{edad})$ e `imc_log` $= \log(1 + \text{imc})$, **sin quitar** la edad y el IMC originales. ¿Por qué se usa `np.log1p` y no `np.log`? Compara el $R^2$ y la RMSE con el modelo base. Después mira los coeficientes de `edad` y `edad_log` (`modelo_log.coef_`) y explica por qué este modelo puede dibujar una curva.

<details>
<summary>💡 <b>Pista</b></summary>

Hay pacientes con edad 0. Para la curva, piensa en cómo cambia $a \cdot \text{edad} + b \cdot \log(1 + \text{edad})$ con $a > 0$ y $b < 0$: ¿qué término domina con edades pequeñas, cuando el logaritmo crece muy deprisa, y cuál con edades grandes? Si quieres comprobarlo, ajusta otro modelo en el que la edad y el IMC se **sustituyan** por sus logaritmos.

</details>

<details>
<summary>✅ <b>Resultado</b></summary>

`np.log(0)` es $-\infty$, y hay bebés con edad 0; `np.log1p(x)` calcula $\log(1 + x)$, que vale 0 en $x = 0$.

$R^2 = 0.6839$ (+0.1522 respecto al modelo base), RMSE = 1586.53 € (−344.57 €) y MAE = 1194.52 €.

Los coeficientes de la edad son 206.3 para `edad` y −2812.2 para `edad_log`. Con edades pequeñas, el logaritmo crece muy deprisa y su coeficiente negativo hace que el gasto previsto **baje** durante la infancia; con edades grandes, el logaritmo casi no cambia y domina el término lineal, que hace **subir** el gasto. La suma de los dos dibuja una curva con un mínimo, parecida a la U de los datos. La mejora no viene de "pasar a logaritmos", sino de tener dos columnas de la edad.

Si se sustituyen la edad y el IMC por sus logaritmos, el $R^2$ cae a 0.2715, mucho peor que el modelo base: el logaritmo de la edad crece cada vez más despacio, justo lo contrario de lo que hacen los gastos. Un logaritmo sirve cuando el efecto de $X$ es cada vez menor ([logaritmos](logaritmos.md)), y aquí el efecto de la edad es cada vez mayor.

</details>

## Paso 4. Polinomio de grado 2

Ejecuta la sección 4.2. `PolynomialFeatures(degree=2)` crea, a partir de las cinco variables, los cuadrados y todos los productos de dos variables. ¿Cuántas columnas tiene el modelo de grado 2 y de dónde sale ese número? Compara su $R^2$ y su RMSE con los modelos anteriores. ¿Qué columnas del grado 2 recogen la curva de la edad y la diferencia creciente entre fumadores y no fumadores?

<details>
<summary>💡 <b>Pista</b></summary>

Con 5 variables: las 5 originales, 5 cuadrados y un producto por cada par de variables distintas. Repasa [polinomios e interacciones](polinomios-interacciones.md): ¿qué término permite una curva con un mínimo y cuál deja que el efecto de la edad dependa del tabaco?

</details>

<details>
<summary>✅ <b>Resultado</b></summary>

| Grado | Columnas | $R^2$ | RMSE |
|---|---|---|---|
| 1 | 5 | 0.5317 | 1931.10 € |
| 2 | 20 | 0.7090 | 1522.14 € |

Las 20 columnas son $5 + 5 + \binom{5}{2} = 5 + 5 + 10$. El grado 2 es el mejor modelo hasta ahora, por encima del logarítmico (0.6839). La curva de la edad la recoge $\text{edad}^2$, y la diferencia creciente entre fumadores y no fumadores, el producto $\text{edad} \times \text{fumador}$, que es una interacción. Algunas columnas no aportan nada: los cuadrados de `fumador`, `sexo_M` y `region_Sur` son copias de las variables originales, porque valen 0 o 1.

El gráfico de predicciones frente a la edad ya no es una banda recta: sigue la curva de los datos.

</details>

## Paso 5. Tramos de edad y de IMC

Ejecuta la sección 4.3. El notebook agrupa la edad en cuatro tramos (0–29, 30–44, 45–59 y 60 o más) y el IMC en las cuatro categorías habituales (bajo peso, normal, sobrepeso y obesidad), sustituye la edad y el IMC por esos tramos y los mete en el modelo como dummies. Anota el $R^2$ y la RMSE e interpreta los coeficientes de los tramos de edad. Después haz la pregunta del notebook: repite el modelo con los tramos codificados como un número con `pd.cut(..., labels=False)` y compara.

<details>
<summary>💡 <b>Pista</b></summary>

Cada coeficiente de un tramo es la diferencia con el tramo de referencia (0–29 años, bajo peso), con las demás variables iguales. Con `labels=False`, `pd.cut` devuelve el número del tramo (0, 1, 2, 3), y el modelo tiene un solo coeficiente para la edad: ¿qué significa ese coeficiente? Revisa [tramos](tramos.md). Para comparar, calcula también el gasto medio de cada tramo de edad con `groupby`.

</details>

<details>
<summary>✅ <b>Resultado</b></summary>

Con los tramos como dummies: $R^2 = 0.6367$ y RMSE = 1701.00 €. Los coeficientes de los tramos de edad son 1043, 3251 y 5953 €: a igual sexo, región, tabaco e IMC, un paciente de 30–44 años gasta 1043 € más que uno de 0–29, y uno de 60 o más, 5953 € más. Los saltos entre tramos consecutivos son de 1043, 2208 y 2702 €, cada vez mayores, como la curva de la edad.

Con los tramos como número (0 a 3): $R^2 = 0.6169$ y RMSE = 1746.57 €. El coeficiente del tramo de edad es 1880: el modelo supone que pasar de un tramo al siguiente suma siempre **los mismos** 1880 €, sea del primero al segundo o del tercero al cuarto. Eso es tratar el número del tramo como una variable continua, que es justo lo que los tramos querían evitar. Con las dummies, cada tramo tiene su propio nivel y los datos deciden cuánto vale cada salto.

Aun con dummies, los tramos quedan por debajo del polinomio de grado 2 (0.7090): dentro de cada tramo todos los pacientes son iguales para el modelo, y con tramos de 15 o 30 años se pierde mucha información. Los tramos sirven cuando hay umbrales reales o cuando hay que explicar el modelo con una tabla.

</details>

## Paso 6. Entrenamiento y prueba

Hasta aquí todos los modelos se han ajustado y evaluado con los mismos 10 000 pacientes. Ejecuta la sección 5: el notebook aparta el 20 % de los pacientes (2000) como conjunto de prueba y vuelve a ajustar el modelo base (5.1), el logarítmico (5.2) y los polinomios de grado 1, 2 y 3 (5.3) solo con los 8000 restantes. Para cada modelo, compara el error de entrenamiento con el de prueba. ¿Hay sobreajuste en alguno? ¿Qué modelo elegirías?

<details>
<summary>💡 <b>Pista</b></summary>

Repasa la tabla de diagnóstico de [sobreajuste](sobreajuste.md): lo que avisa del sobreajuste es un error de prueba mucho mayor que el de entrenamiento, o que suba al añadir complejidad. Fíjate también en que las columnas polinómicas se crean con `fit_transform` en el entrenamiento y con `transform` en la prueba.

</details>

<details>
<summary>✅ <b>Resultado</b></summary>

| Modelo | $R^2$ entrenamiento | $R^2$ prueba | RMSE entrenamiento | RMSE prueba |
|---|---|---|---|---|
| base (= grado 1) | 0.5357 | 0.5141 | 1931.85 € | 1929.33 € |
| logarítmico | 0.6843 | 0.6821 | 1593.18 € | 1560.64 € |
| grado 2 | 0.7130 | 0.6917 | 1519.00 € | 1536.76 € |
| grado 3 | 0.7211 | 0.7034 | 1497.35 € | 1507.42 € |

No hay sobreajuste en ninguno: en todos, el error de prueba es prácticamente igual que el de entrenamiento (la diferencia no llega a 35 €, y en el logarítmico la prueba sale incluso algo mejor), y al pasar del grado 2 al 3 el error de prueba **baja**. Con 8000 pacientes de entrenamiento hay datos de sobra para estimar las 55 columnas del grado 3.

El grado 3 es el que menos se equivoca con datos nuevos (1507 €), pero gana al grado 2 por solo 29 € con casi el triple de columnas. Si el modelo tiene que explicarse (por ejemplo, para justificar las primas), un modelo más pequeño con las columnas que de verdad importan, la edad, su cuadrado, el tabaco y la interacción edad × fumador, como en [polinomios e interacciones](polinomios-interacciones.md), predice casi igual y se interpreta coeficiente a coeficiente.

La celda final dibuja las predicciones del grado 3 frente a la edad para todos los pacientes; es una curva parecida a la del grado 2.

</details>

## Paso 7. Con pocos datos

Es la tarea final de la sección 5.3. Para ver el sobreajuste, repite los polinomios de grado 1 a 5 con solo 150 pacientes de entrenamiento: cambia `test_size=0.2` por `train_size=150` en `train_test_split` y añade los grados 4 y 5 al bucle. ¿Qué pasa con el error de entrenamiento al subir el grado? ¿Y con el de prueba? ¿Qué grado elegirías ahora?

<details>
<summary>💡 <b>Pista</b></summary>

El conjunto de prueba son ahora los 9850 pacientes restantes. Compara con la tabla de [sobreajuste](sobreajuste.md#el-experimento-polinomios-de-grado-1-a-5), que hace exactamente este experimento.

</details>

<details>
<summary>✅ <b>Resultado</b></summary>

| Grado | Columnas | RMSE entrenamiento | RMSE prueba |
|---|---|---|---|
| 1 | 5 | 1896 € | 1958 € |
| 2 | 20 | 1477 € | 1578 € |
| 3 | 55 | 1368 € | 1714 € |
| 4 | 125 | 1319 € | 1962 € |
| 5 | 251 | 1250 € | 2887 € |

El error de entrenamiento baja en cada grado, y el de prueba dibuja una U: mínimo en el grado 2 y, con grado 5, peor que la recta. Con 150 pacientes, el grado 3 que antes era el mejor ya sobreajusta. Elegiría el grado 2. La complejidad que conviene depende de cuántos datos hay para estimarla.

</details>

[← Sobreajuste](sobreajuste.md) [Volver al tema ↑](index.md)
