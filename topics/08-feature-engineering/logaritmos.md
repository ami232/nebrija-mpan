# 8.3 Logaritmos

> Versión web, con demos interactivas: <https://alberpro.com/nebrija-mpan/topics/08-feature-engineering/logaritmos/>

**Antes de empezar:** esta página usa el [modelo de regresión lineal múltiple](../06-regresion-lineal-multiple/modelo.md) y su interpretación, y los [gráficos de residuos](../06-regresion-lineal-multiple/diagnostico.md). La idea de crear columnas nuevas a partir de las originales está en [por qué crear variables nuevas](variables-nuevas.md).

## Cuando lo natural es pensar en porcentajes

Un responsable de precios pregunta: "si subo el precio un 10 %, ¿cuántas unidades pierdo?". Un director de recursos humanos: "¿cuánto más cobra, en porcentaje, quien tiene un año más de formación?". Ninguno pregunta en euros ni en unidades, sino en **porcentajes**. Y tiene sentido: subir 1 € el precio de un producto de 2 € no es lo mismo que subirlo en uno de 200 €, pero subirlo un 10 % se parece mucho en los dos casos.

La regresión lineal que conocemos habla en unidades: cada unidad más de $X$ suma $\beta_1$ unidades a $Y$, siempre lo mismo. Cuando la relación real es de porcentajes, una recta encaja mal. La curva de demanda de la figura (52 semanas de ventas de un producto, simuladas, con precios entre 2 y 6 €) es un ejemplo: a precios bajos, cada euro más hace perder muchas unidades, y a precios altos, pocas. Una recta no puede seguir esa forma. Con los logaritmos de las dos variables, los puntos quedan alineados.

![Unidades vendidas frente al precio en escala original (una curva) y en logaritmos (una recta)](img/loglog.png)

Esta página explica por qué pasa eso y, sobre todo, cómo se leen los coeficientes cuando $Y$, $X$ o las dos entran en logaritmos.

## Por qué el logaritmo convierte porcentajes en sumas

El logaritmo tiene una propiedad que lo explica todo: transforma productos en sumas, $\log(a \cdot b) = \log a + \log b$. Subir $Y$ un 10 % es multiplicarlo por 1.10, y en escala logarítmica eso es **sumar** una cantidad fija:

$$\log(1.10 \cdot Y) = \log Y + \log 1.10 = \log Y + 0.0953.$$

Da igual que $Y$ valga 1 000 € o 100 000 €: una subida del 10 % suma siempre 0.0953 a $\log Y$. Los cambios proporcionales en $Y$ son cambios constantes en $\log Y$, y los cambios constantes son justo lo que describe una regresión lineal.

Para cambios pequeños hay además una aproximación muy útil: la diferencia de logaritmos es casi igual al cambio relativo. Subir un 3 % suma $\log 1.03 = 0.0296$, casi exactamente 0.03. Subir un 10 % suma 0.0953, todavía cerca de 0.10. Pero subir un 50 % suma $\log 1.5 = 0.405$, lejos de 0.50: la aproximación solo vale para cambios de hasta un 10 o un 20 %.

> 📘 **Definición: logaritmo natural y cambio relativo**
>
> El **logaritmo natural** $\log x$ (en Python, `np.log`) es la función inversa de la exponencial: $\log x = a$ si $e^a = x$, con $e \approx 2.718$. Solo existe para $x > 0$. Para cualquier $c > 0$ se cumple $\log(c \cdot x) = \log c + \log x$, y para un cambio relativo pequeño $r$,
> $$\log(1 + r) \approx r,$$
> de modo que un aumento de 0.01 en $\log Y$ equivale, aproximadamente, a un aumento del 1 % en $Y$.

En estadística, $\log$ sin más es el logaritmo natural, no el decimal. Las lecturas en porcentaje de esta página solo valen con el natural.

Como el logaritmo no existe para 0 ni para valores negativos, una variable con ceros (visitas, unidades devueltas, gasto en publicidad de un mes sin campaña) no se puede transformar directamente. Lo habitual es usar $\log(1 + X)$, en Python `np.log1p`, que vale 0 cuando $X = 0$ y se parece a $\log X$ cuando $X$ es grande. Con esa transformación, las lecturas en porcentaje solo son aproximadas, y únicamente para valores de $X$ bastante mayores que 1.

## Cuatro modelos según dónde va el logaritmo

El logaritmo se puede poner en $Y$, en $X$ o en las dos. Cada opción da un modelo distinto, con una lectura distinta de $\beta_1$. Por costumbre se nombran con dos palabras, la primera para $Y$ y la segunda para $X$: el modelo **log-lin** tiene $\log Y$ y $X$ sin transformar. Veamos los tres nuevos con un ejemplo cada uno. Los tres usan datos simulados; el código está en la sección "En Python".

### log-log: el coeficiente es una elasticidad

Volvamos a la demanda. Con los logaritmos del precio y de las unidades, la recta ajustada es

$$\widehat{\log(\text{unidades})} = 8.13 - 1.589 \cdot \log(\text{precio}).$$

Si el precio sube un 1 %, $\log(\text{precio})$ sube aproximadamente 0.01, así que $\log(\text{unidades})$ cambia en $-1.589 \cdot 0.01 = -0.0159$, es decir, las unidades bajan aproximadamente un 1.59 %. El coeficiente es directamente el **cambio porcentual de $Y$ por cada 1 % de $X$**. En economía esa cantidad tiene nombre: la **elasticidad**.

> 📘 **Definición: elasticidad**
>
> La **elasticidad** de $Y$ respecto a $X$ es el cambio porcentual de $Y$ cuando $X$ aumenta un 1 %. En el modelo **log-log**
> $$\log Y = \beta_0 + \beta_1 \log X + \varepsilon,$$
> la elasticidad es constante e igual a $\beta_1$: un 1 % más de $X$ se asocia con un $\beta_1$ % de cambio en $Y$.

> ✏️ **Ejemplo resuelto: ¿conviene subir el precio?**
>
> Con una elasticidad precio de $-1.589$, ¿qué pasa con los **ingresos** (precio × unidades) si el precio sube un 1 %?
>
> 1. Los ingresos son $I = p \cdot q$, así que $\log I = \log p + \log q$.
> 2. Si el precio sube un 1 %, $\log p$ sube 0.01 y $\log q$ baja $1.589 \cdot 0.01 = 0.0159$.
> 3. En total, $\log I$ cambia en $0.01 - 0.0159 = -0.0059$: los ingresos bajan aproximadamente un 0.59 %.
>
> La regla general: los ingresos suben con el precio si la elasticidad está entre $-1$ y 0 (demanda **inelástica**), y bajan si es menor que $-1$ (demanda **elástica**), porque entonces las unidades caen en mayor proporción que lo que sube el precio. Con esta demanda, subir el precio es mala idea; si acaso, convendría bajarlo.
>
> Para cambios grandes no hay que fiarse de la aproximación. Una subida del 10 % multiplica las unidades por $1.10^{-1.589} = 0.859$ (un 14.1 % menos) y los ingresos por $1.10 \cdot 0.859 = 0.945$ (un 5.5 % menos), no por el $10 \cdot 0.59 = 5.9$ % que daría multiplicar.

El modelo log-log ajusta mejor que la recta: $R^2 = 0.926$, frente a 0.775 con precio y unidades sin transformar. Pero la razón principal para usarlo es la pregunta de negocio: el responsable de precios quiere una elasticidad, y este modelo la da en un solo número, con su intervalo de confianza (aquí, de $-1.72$ a $-1.46$).

### log-lin: cada unidad de $X$ cambia $Y$ en un porcentaje

Con los salarios de 200 empleados simulados y sus años de formación (de 10 a 20), el modelo con el logaritmo del salario es

$$\widehat{\log(\text{salario})} = 9.534 + 0.0836 \cdot \text{formación}.$$

Un año más de formación suma 0.0836 a $\log(\text{salario})$. Por la aproximación anterior, eso es **un 8.4 % más de salario**, aproximadamente. El cálculo exacto deshace el logaritmo: sumar 0.0836 a $\log Y$ es multiplicar $Y$ por $e^{0.0836} = 1.0871$, un 8.7 % más.

> 📘 **Definición: modelo log-lin**
>
> En el modelo
> $$\log Y = \beta_0 + \beta_1 X + \varepsilon,$$
> cada unidad más de $X$ multiplica $Y$ (su mediana; ver más abajo) por $e^{\beta_1}$, es decir, la cambia en un $100 \cdot (e^{\beta_1} - 1)$ %. Si $|\beta_1|$ es pequeño (hasta 0.1 o 0.2), ese cambio es aproximadamente $100 \cdot \beta_1$ %.

Que el efecto sea un porcentaje significa que en euros no es constante. Pasar de 12 a 13 años de formación, con un salario previsto de unos 37 700 €, suma algo más de 3 200 €; pasar de 16 a 17, con unos 52 600 €, suma unos 4 600 €. Para los salarios, los precios o las ventas, esa forma suele ser más realista que una cantidad fija.

### lin-log: duplicar $X$ suma siempre lo mismo a $Y$

Con las ventas y la publicidad de 60 tiendas simuladas, ambas en miles de €, el modelo con el logaritmo de la publicidad es

$$\widehat{\text{ventas}} = 50.7 + 19.95 \cdot \log(\text{publicidad}).$$

Un 1 % más de publicidad suma 0.01 a $\log(\text{publicidad})$ y, por tanto, $19.95 \cdot 0.01 = 0.20$ mil € a las ventas. Una lectura más útil: duplicar la publicidad suma $\log 2 = 0.693$ al logaritmo, así que las ventas suben $19.95 \cdot 0.693 = 13.8$ mil €. Y eso es igual pasando de 5 a 10 mil € de publicidad que de 50 a 100: los primeros 5 mil € extra rinden lo mismo que los últimos 50 mil. Es un modelo de **rendimientos decrecientes**: cada euro de publicidad rinde menos que el anterior.

> 📘 **Definición: modelo lin-log**
>
> En el modelo
> $$Y = \beta_0 + \beta_1 \log X + \varepsilon,$$
> un 1 % más de $X$ se asocia con $\beta_1 / 100$ unidades más de $Y$, y multiplicar $X$ por $c$ suma $\beta_1 \log c$ unidades a $Y$ (duplicarlo, $0.693 \, \beta_1$).

### Resumen de las cuatro lecturas

| Modelo | Forma | Cómo se lee $\beta_1$ |
|---|---|---|
| lin-lin | $Y = \beta_0 + \beta_1 X$ | +1 unidad de $X$ → $+\beta_1$ unidades de $Y$ |
| log-lin | $\log Y = \beta_0 + \beta_1 X$ | +1 unidad de $X$ → $+100\,\beta_1$ % de $Y$ (exacto: $100(e^{\beta_1} - 1)$ %) |
| lin-log | $Y = \beta_0 + \beta_1 \log X$ | +1 % de $X$ → $+\beta_1 / 100$ unidades de $Y$ |
| log-log | $\log Y = \beta_0 + \beta_1 \log X$ | +1 % de $X$ → $+\beta_1$ % de $Y$ (elasticidad) |

En un modelo con varios predictores, cada uno puede entrar como le convenga: el precio en logaritmo, el número de tiendas sin transformar, una variable *dummy* (que vale 0 o 1) siempre sin transformar. Cada coeficiente se lee con la fila de la tabla que le corresponde, y como siempre en la regresión múltiple, manteniendo constantes los demás predictores. Una *dummy* en un modelo con $\log Y$ se lee como el modelo log-lin: $e^{\beta} - 1$ es la diferencia porcentual entre su categoría y la de referencia.

## El logaritmo de $Y$ y el embudo de los residuos

Hay una segunda razón para usar $\log Y$, que no tiene que ver con la pregunta sino con las suposiciones del modelo. Con importes (precios, ventas, gastos), los errores suelen ser proporcionales al tamaño: una vivienda de un millón se desvía de su precio previsto en decenas de miles de euros, y una de cien mil, en miles. En el gráfico de residuos frente a valores ajustados aparece un **embudo**: la varianza no es constante (heterocedasticidad). Si el error es de un porcentaje parecido en todas las observaciones, en escala logarítmica tiene la misma varianza en todas, y el embudo desaparece. La página de diagnóstico del tema de regresión múltiple tiene un ejemplo resuelto con viviendas en [qué hacer cuando falla una suposición](../06-regresion-lineal-multiple/diagnostico.md#qué-hacer-cuando-falla-una-suposición).

Volver a euros tiene un detalle. El modelo predice la media de $\log Y$, y $e^{\widehat{\log Y}}$ no es la media de $Y$, sino, aproximadamente, su **mediana**. Si los errores en logaritmos son simétricos, la mitad de los valores reales queda por encima de esa predicción y la mitad por debajo; pero como al exponenciar los errores positivos se estiran más que los negativos, la media en euros queda por encima de la mediana. Con los salarios, la media de $e^{\widehat{\log Y}}$ es 50 881 €, por debajo del salario medio real de 51 902 €. Si lo que interesa es el total (la masa salarial de una empresa, los ingresos de una cadena), hay que corregirlo: si los errores son normales con varianza $s^2$, la media es $e^{\widehat{\log Y}} \cdot e^{s^2/2}$. Aquí $s^2 = 0.041$ y el factor es 1.021, un 2 %.

## El logaritmo no es automático: hay que comprobarlo

Es tentador tomar el logaritmo de cualquier importe "porque es asimétrico". Los gastos médicos simulados de este tema son un buen contraejemplo. Su distribución tiene una cola a la derecha (asimetría de 0.97), pero tras el logaritmo la asimetría pasa a $-1.47$: la cola se va al otro lado y queda peor que antes. La causa es que hay muchos gastos muy pequeños (la simulación pone un suelo de 100 €), y el logaritmo estira precisamente los valores pequeños: la distancia entre 100 y 1 000 € pasa a ser la misma que entre 1 000 y 10 000. Además, la curva de los gastos con la edad no se arregla con un logaritmo, sino con un término cuadrático, como se ve en [polinomios e interacciones](polinomios-interacciones.md).

La regla práctica es la de siempre: se ajusta el modelo, se miran los residuos y se elige la transformación que los deja sin patrón y que responde a la pregunta de negocio. El logaritmo encaja cuando los cambios son proporcionales, los valores son todos positivos y lejos de cero, y la cola es hacia la derecha.

> ⚠️ **Errores frecuentes**
>
> - **Leer $\beta_1$ en unidades cuando hay un logaritmo.** En un modelo log-lin, $\beta_1 = 0.08$ no son 0.08 euros: es un 8 %. Antes de interpretar un coeficiente, mira en qué escala están $Y$ y su $X$.
> - **Usar $100 \cdot \beta_1$ % con coeficientes grandes.** Un coeficiente de 0.7 en un modelo log-lin no es un 70 % más, sino $e^{0.7} - 1 = 101$ %. Para $|\beta_1| > 0.1$ o 0.2, usa la fórmula exacta.
> - **Comparar el $R^2$ de un modelo con $Y$ y otro con $\log Y$.** Miden la variabilidad explicada de variables distintas. Para compararlos, calcula las predicciones de los dos en euros y compara sus errores en datos de prueba.
> - **Tomar el logaritmo de una variable con ceros o negativos.** `np.log(0)` da $-\infty$ y el ajuste falla. Usa `np.log1p` con ceros, o deja la variable sin transformar.
> - **Exponenciar la predicción y tomarla como media.** $e^{\widehat{\log Y}}$ estima la mediana; para totales hay que corregirla.
> - **Usar el logaritmo decimal.** Las lecturas en porcentaje solo valen con el natural (`np.log`, no `np.log10`).

## En Python

Los tres conjuntos de datos simulados de esta página. Se generan en este orden con la misma semilla, así que salen siempre los mismos números:

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

rng = np.random.default_rng(8)

# Demanda: 52 semanas, log(unidades) = 8 - 1.5 log(precio) + error
precio = rng.uniform(2, 6, 52).round(2)
cantidad = np.exp(8 - 1.5 * np.log(precio) + rng.normal(0, 0.12, 52)).round()
demanda = pd.DataFrame({"precio": precio, "cantidad": cantidad})

# Salarios: 200 empleados, log(salario) = 9.6 + 0.08 formación + error
formacion = rng.integers(10, 21, 200)
salario = np.exp(9.6 + 0.08 * formacion + rng.normal(0, 0.2, 200)).round(-2)
empleados = pd.DataFrame({"formacion": formacion, "salario": salario})

# Publicidad: 60 tiendas, ventas = 50 + 20 log(publicidad) + error (miles de €)
publicidad = rng.uniform(1, 100, 60).round(1)
ventas = (50 + 20 * np.log(publicidad) + rng.normal(0, 6, 60)).round(1)
tiendas = pd.DataFrame({"publicidad": publicidad, "ventas": ventas})

print(demanda.head())
```

```text
   precio  cantidad
0    3.31     431.0
1    5.95     178.0
2    3.27     650.0
3    5.15     256.0
4    5.48     251.0
```

En una fórmula de statsmodels, `np.log(x)` transforma la variable dentro del modelo, sin crear una columna nueva. El modelo log-log y su elasticidad:

```python
loglog = smf.ols("np.log(cantidad) ~ np.log(precio)", data=demanda).fit()
lineal = smf.ols("cantidad ~ precio", data=demanda).fit()
b = loglog.params["np.log(precio)"]
print(f"Elasticidad: {b:.3f}, IC 95 %: {loglog.conf_int().loc['np.log(precio)'].round(2).tolist()}")
```

```text
Elasticidad: -1.589, IC 95 %: [-1.72, -1.46]
```

```python
print(f"R² log-log: {loglog.rsquared:.3f}   R² lineal: {lineal.rsquared:.3f}")
```

```text
R² log-log: 0.926   R² lineal: 0.775
```

```python
print(f"Precio +10 %: unidades x {1.10 ** b:.3f}, ingresos x {1.10 * 1.10 ** b:.3f}")
```

```text
Precio +10 %: unidades x 0.859, ingresos x 0.945
```

El modelo log-lin, con la lectura aproximada y la exacta, y la corrección para pasar de la mediana a la media:

```python
loglin = smf.ols("np.log(salario) ~ formacion", data=empleados).fit()
b = loglin.params["formacion"]
print(f"Coeficiente: {b:.4f} -> aprox. {100 * b:.1f} %, exacto {100 * (np.exp(b) - 1):.1f} %")
```

```text
Coeficiente: 0.0836 -> aprox. 8.4 %, exacto 8.7 %
```

```python
pred_mediana = np.exp(loglin.fittedvalues)
s2 = loglin.mse_resid
print(f"Media de exp(predicción): {pred_mediana.mean():.0f} €   salario medio real: {empleados['salario'].mean():.0f} €")
```

```text
Media de exp(predicción): 50881 €   salario medio real: 51902 €
```

```python
print(f"Factor de corrección exp(s²/2) = {np.exp(s2 / 2):.3f}")
```

```text
Factor de corrección exp(s²/2) = 1.021
```

El modelo lin-log y lo que suma duplicar la publicidad:

```python
linlog = smf.ols("ventas ~ np.log(publicidad)", data=tiendas).fit()
b = linlog.params["np.log(publicidad)"]
print(f"Coeficiente: {b:.2f}")
```

```text
Coeficiente: 19.95
```

```python
print(f"+1 % de publicidad: +{b / 100:.2f} mil €;  duplicarla: +{b * np.log(2):.1f} mil €")
```

```text
+1 % de publicidad: +0.20 mil €;  duplicarla: +13.8 mil €
```

```python
nuevas = pd.DataFrame({"publicidad": [5, 10, 50, 100]})
print(linlog.predict(nuevas).round(1).tolist())
```

```text
[82.8, 96.7, 128.8, 142.6]
```

Para comprobar si el logaritmo arregla la asimetría de una variable, compara la asimetría (`skew`) antes y después; si los datos tienen ceros, usa `np.log1p`:

```python
print(f"Asimetría del salario: {empleados['salario'].skew():.2f}  de log(salario): {np.log(empleados['salario']).skew():.2f}")
```

```text
Asimetría del salario: 0.53  de log(salario): -0.16
```

```python
print(np.log1p([0, 1, 10, 1000]).round(3))
```

```text
[0.    0.693 2.398 6.909]
```

> ✅ **Lo esencial**
>
> - El logaritmo convierte multiplicaciones en sumas: subir $Y$ un 10 % suma siempre 0.0953 a $\log Y$, y para cambios pequeños $\Delta \log Y$ es aproximadamente el cambio relativo.
> - En un modelo log-log, $\beta_1$ es una elasticidad: un 1 % más de $X$ se asocia con un $\beta_1$ % de cambio en $Y$. Con una elasticidad precio menor que $-1$, subir el precio reduce los ingresos.
> - En un modelo log-lin, cada unidad de $X$ cambia $Y$ en un $100(e^{\beta_1} - 1)$ %, aproximadamente $100\,\beta_1$ % si $\beta_1$ es pequeño. En un lin-log, duplicar $X$ suma $0.693\,\beta_1$ unidades a $Y$: rendimientos decrecientes.
> - El logaritmo de $Y$ suele quitar el embudo de los residuos con importes, pero $e^{\widehat{\log Y}}$ estima la mediana, no la media.
> - El logaritmo exige valores positivos y no siempre ayuda: se comprueba con los residuos y la asimetría, como cualquier otra transformación.

## Ejercicios

**1.** Calcula, sin aproximar, cuánto suma a $\log Y$ una subida del 20 % de $Y$, y cuánto una bajada del 10 %. ¿Qué error se comete si se usa la aproximación $\log(1 + r) \approx r$ en cada caso?

<details>
<summary>✅ <b>Solución</b></summary>

Una subida del 20 % suma $\log 1.20 = 0.182$; la aproximación diría 0.20, un error de 0.018 (un 10 % del valor). Una bajada del 10 % suma $\log 0.90 = -0.105$; la aproximación diría $-0.10$, un error de 0.005. La aproximación funciona mejor cuanto más pequeño es el cambio y se nota antes con las subidas grandes.

</details>

**2.** Un modelo de la demanda de un servicio da $\widehat{\log(\text{clientes})} = 6.2 - 0.6 \cdot \log(\text{precio})$. Interpreta el coeficiente. Si la empresa sube el precio un 1 %, ¿qué pasa con sus ingresos, aproximadamente?

<details>
<summary>✅ <b>Solución</b></summary>

La elasticidad precio es $-0.6$: cada 1 % de subida del precio se asocia con un 0.6 % menos de clientes. Los ingresos cambian en $1 - 0.6 = 0.4$ %, es decir, suben un 0.4 % aproximadamente. La demanda es inelástica (la elasticidad está entre $-1$ y 0): los clientes que se pierden no compensan lo que se gana con cada uno.

</details>

**3.** Un modelo de salarios da $\widehat{\log(\text{salario})} = 10.1 + 0.035 \cdot \text{experiencia} + 0.15 \cdot \text{máster}$, con la experiencia en años y máster una *dummy* (1 si la persona tiene un máster). Interpreta los dos coeficientes, con la lectura aproximada y la exacta.

<details>
<summary>✅ <b>Solución</b></summary>

- **Experiencia:** cada año más, a igualdad de máster, se asocia con un salario $100 \cdot 0.035 = 3.5$ % mayor (exacto: $e^{0.035} - 1 = 3.56$ %). La aproximación es casi perfecta porque el coeficiente es pequeño.
- **Máster:** a igual experiencia, quien tiene máster cobra aproximadamente un 15 % más (exacto: $e^{0.15} - 1 = 16.2$ %). Aquí la diferencia ya se nota: con un coeficiente de 0.15, conviene dar la lectura exacta.

</details>

**4.** Con el modelo de la publicidad, $\widehat{\text{ventas}} = 50.7 + 19.95 \cdot \log(\text{publicidad})$ (las dos en miles de €), una tienda que gasta 20 mil € en publicidad se plantea pasar a 30 mil. ¿Cuánto suben las ventas previstas? ¿Compensa, si el margen de las ventas es del 40 %?

<details>
<summary>✅ <b>Solución</b></summary>

Pasar de 20 a 30 multiplica la publicidad por 1.5, así que las ventas suben $19.95 \cdot \log 1.5 = 19.95 \cdot 0.405 = 8.1$ mil €. Con un margen del 40 %, eso deja $0.40 \cdot 8.1 = 3.2$ mil € de beneficio, frente a 10 mil € más de gasto en publicidad. No compensa. Con rendimientos decrecientes, cada euro extra rinde menos, y llega un punto en que deja de pagarse.

</details>

**5.** Un analista ajusta dos modelos para las ventas de unas tiendas: uno con las ventas en euros ($R^2 = 0.71$) y otro con su logaritmo ($R^2 = 0.64$), y concluye que el primero es mejor. ¿Es correcta la conclusión? ¿Cómo los compararías?

<details>
<summary>✅ <b>Solución</b></summary>

No. Los dos $R^2$ miden la proporción de variabilidad explicada de variables distintas (las ventas y su logaritmo), así que no son comparables. Para compararlos hay que ponerlos en la misma escala: pasar las predicciones del modelo logarítmico a euros (con $e^{\widehat{\log Y}}$, corregido por $e^{s^2/2}$ si interesa la media) y comparar el error de los dos, idealmente con datos de prueba que ninguno haya visto. También hay que mirar los residuos: si el modelo en euros tiene un embudo claro, sus p-valores e intervalos no son fiables aunque su $R^2$ sea mayor.

</details>

**6.** Una aseguradora modela $\log(\text{gasto})$ y predice, para un cliente, $\widehat{\log(\text{gasto})} = 7.6$, con $s^2 = 0.36$ en los residuos. ¿Qué gasto mediano predice el modelo? Si tiene 1 000 clientes con esa misma predicción, ¿qué gasto total debería provisionar?

<details>
<summary>✅ <b>Solución</b></summary>

El gasto mediano es $e^{7.6} = 1\,998$ €: la mitad de esos clientes gastará menos y la mitad más. Para el total hace falta la media, que es $e^{7.6} \cdot e^{0.36/2} = 1\,998 \cdot 1.197 = 2\,392$ €. El total a provisionar es unos $1\,000 \cdot 2\,392 = 2.39$ millones de €, no los 2.0 millones que saldrían de la mediana: provisionar con la mediana dejaría la reserva un 16 % corta.

</details>

[← Polinomios e interacciones](polinomios-interacciones.md) [Siguiente: Tramos →](tramos.md)
