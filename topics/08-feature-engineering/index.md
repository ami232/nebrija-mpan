# 8. Feature engineering y transformaciones

> Versión web, con demos interactivas: <https://alberpro.com/nebrija-mpan/topics/08-feature-engineering/>

La regresión lineal ajusta una combinación lineal de las variables que le damos. Con las variables tal como vienen en los datos, eso significa rectas: un año más de edad suma siempre lo mismo al gasto, y un fumador gasta siempre la misma cantidad más que un no fumador, tenga la edad que tenga. Muchas relaciones de negocio no son así: los gastos médicos crecen cada vez más deprisa con la edad, la demanda cae en porcentaje cuando sube el precio y cada euro de publicidad rinde menos que el anterior. Este tema enseña a **crear variables nuevas** a partir de las originales (cuadrados, productos, logaritmos, tramos) para que el mismo modelo lineal describa esas relaciones, a **interpretar** sus coeficientes y a comprobar con datos nuevos que las variables añadidas mejoran las predicciones en lugar de memorizar la muestra. A crear esas variables se le llama ***feature engineering*** (ingeniería de variables).

## El hilo del tema

Un mismo caso recorre casi todo el tema: una aseguradora que quiere predecir el gasto médico anual de sus clientes a partir de su edad, sexo, índice de masa corporal, si fuman y su región, con 10 000 pacientes simulados.

1. **[Por qué crear variables nuevas](variables-nuevas.md).** El modelo lineal con las variables originales deja una curva en los residuos. Un modelo lineal lo es en los coeficientes, no en las variables, así que basta con darle columnas transformadas. Variables *dummy* para las categorías y qué transformación probar según lo que muestran los residuos.
2. **[Polinomios e interacciones](polinomios-interacciones.md).** Un término $X^2$ permite una curva con un mínimo o un máximo; una interacción $X \times Z$ deja que el efecto de $X$ dependa de $Z$. Cómo se interpretan y cómo se crean con `PolynomialFeatures`.
3. **[Logaritmos](logaritmos.md).** Los modelos log-lin, lin-log y log-log, en los que los coeficientes se leen como porcentajes y elasticidades, y cuándo el logaritmo de $Y$ corrige un embudo en los residuos.
4. **[Tramos](tramos.md).** Agrupar una variable numérica en tramos permite saltos a cambio de perder detalle. Los tramos entran como *dummies*, no como un número 0, 1, 2, 3.
5. **[Sobreajuste](sobreajuste.md).** Cada variable nueva mejora el ajuste a los datos de entrenamiento. Solo el error con datos de prueba dice si el modelo predice mejor.
6. **[Práctica guiada](practica.md).** El notebook de ejercicios paso a paso: modelo base, logaritmos, polinomios, tramos y evaluación con entrenamiento y prueba.

Cada página tiene ejemplos resueltos, código Python, un resumen ("Lo esencial") y ejercicios con la solución desarrollada. Sigue el orden: cada página usa lo anterior.

## Objetivos

Al terminar el tema deberías ser capaz de:

- [ ] Reconocer en los residuos de un modelo lineal qué transformación de las variables conviene probar.
- [ ] Incluir variables categóricas con *dummies* y explicar por qué una variable con $k$ categorías entra con $k - 1$.
- [ ] Añadir términos cuadráticos e interacciones, interpretar sus coeficientes y calcular dónde está el mínimo o el máximo de una parábola.
- [ ] Interpretar los coeficientes de los modelos log-lin, lin-log y log-log como cambios porcentuales y elasticidades.
- [ ] Agrupar una variable en tramos con pandas e incluirlos correctamente en el modelo.
- [ ] Detectar el sobreajuste comparando el error de entrenamiento con el de prueba, y aplicar las transformaciones sin usar los datos de prueba.

## Antes de empezar

Este tema parte de la [regresión lineal múltiple](../06-regresion-lineal-multiple/index.md): la [interpretación de los coeficientes con las demás variables constantes, las variables indicadoras y las interacciones](../06-regresion-lineal-multiple/modelo.md), el [$R^2$ ajustado y la evaluación con entrenamiento y prueba](../06-regresion-lineal-multiple/seleccion.md) y los [gráficos de residuos](../06-regresion-lineal-multiple/diagnostico.md). También usa los logaritmos y la función exponencial: $\log$ es siempre el logaritmo natural (`np.log` en Python), y $e^{\log x} = x$.

## Notación

| Símbolo | Significado |
|---|---|
| $X^2$, $X \times Z$ | término cuadrático de $X$; interacción (producto) de $X$ y $Z$ |
| $X^* = -\beta_1 / (2\beta_2)$ | valor de $X$ en el mínimo o el máximo de la parábola $\beta_1 X + \beta_2 X^2$ |
| $\log Y$, $\log X$ | logaritmo natural de $Y$ o de $X$ |
| $D_c$ | variable *dummy* de la categoría $c$: vale 1 en esa categoría y 0 en las demás |
| RMSE | raíz del error cuadrático medio (*root mean squared error*): el error típico de las predicciones, en las unidades de $Y$ |

## Material complementario

El **notebook de ejercicios** es la base de la [práctica guiada](practica.md): genera los gastos médicos y compara el modelo lineal con las transformaciones logarítmicas, polinómicas y por tramos, primero con todos los datos y después con entrenamiento y prueba.

- **Ejercicios: transformaciones** &nbsp; [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ami232/nebrija-mpan/blob/main/topics/08-feature-engineering/exercises.ipynb) &nbsp; [descargar .ipynb](exercises.ipynb)

La **[guía de referencia](../../reference/modelos-predictivos.md)** reúne las fórmulas de todo el curso en una página.

## Slides

Las **slides de clase** son el apoyo que usamos en el aula. Resumen el tema, pero no sustituyen a estas páginas.

📄 [Slides (PDF)](slides.pdf)

[Empezar: Por qué crear variables nuevas →](variables-nuevas.md)
