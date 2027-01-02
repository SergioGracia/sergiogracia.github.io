titulo: 1.442 colores
tipo: juguete
estado: en vivo
fecha: 2027-01-02
orden: 1
resumen: Un canal de YouTube que publica cuatro vídeos al día de cinco segundos: un color plano con su código encima. Recorre el círculo cromático del negro al blanco y tarda un año. No enseña nada.
---

::: ficha
Máquina: Pi 5
Formato: 9:16, 5 s
Piezas: 1.442
Arranque: 2 ene 2027
:::

Cada vídeo es un color a pantalla completa, el número que ocupa en la serie y su código hexadecimal. Sin música, sin voz y sin corte. Cuatro al día (09, 13, 17 y 21, hora de Madrid) durante 361 días, del #000000 al #FFFFFF. El último sale el 28 de diciembre de 2027.

![Fotograma de la pieza 1305: un azul plano con el número y el hex](/img/colores-1305.png "movil")

## El orden

No es aleatorio: son cuatro vueltas al círculo cromático con la saturación al 100 %, cada vuelta a una luminosidad distinta (35, 43, 51 y 59 %), 360 pasos por vuelta, más el negro al principio y el blanco al final. El resultado son 1.442 colores distintos, y quien entra un día cualquiera ve de un vistazo por dónde va la serie sin leer una línea de descripción.

El orden anterior era peor: recorrer el cubo RGB completo a cuatro vídeos al día son 11.491 años. Nadie acaba una serie que dura once milenios.

## Cómo se hace

Un script calcula el color, lo pinta en 1080x1920 a 30 fotogramas por segundo y le pone el número y el hex en el color que dé más contraste (blanco o negro, medido con la fórmula de WCAG; el peor caso de la serie queda en 4,58:1). Entrada de 0,4 s desde el color anterior y salida de 0,25 s a negro, para que cada pieza se lea como una pieza y no como una pantalla que se enciende.

La cola está en una base de datos con las 1.442 filas y la fecha de cada una. Un cron a las 08:30 renderiza lo que falte y sube las cuatro del día siguiente, con guardia de cuota (6.400 de las 10.000 unidades diarias que da YouTube), y solo avisa si falla.

## Lo que se rompió

Tres cosas, y las tres por detalles que no se ven hasta que están delante:

- **El comodín del `client_secret` cogió el cliente equivocado.** En la carpeta había un cliente OAuth viejo de otra herramienta, de tipo interno, y la autorización devolvía 403 `org_internal`. Ahora se imprime el `client_id` antes de abrir el navegador.
- **El correo del canal no lleva la h que sí lleva el nombre.** La cuenta es `thecromaticchannel@gmail.com` y el canal es `@TheChromaticChannel`. O se entra con el `login_hint` correcto o no se entra.
- **Subir no deja reprogramar.** Con el permiso de subida a secas, el vídeo se queda con la hora que le diste; para mover la fecha hubo que reautorizar con `youtube.force-ssl`. Y como la serie empezó el mismo día que se montó, hubo que reprogramar los cuatro del primer día.

## Por qué

No hay monetización, ni calendario editorial, ni métrica que justifique nada. Es una chorrada de las buenas: un año de vídeos que no le sirven a nadie y que existen porque se podían hacer en una tarde. Si dentro de tres meses me aburro, el canal se queda sin subidas y no pasa nada; lo que no va a pasar es que me ponga a mirar las visitas.

*Datos comprobados el 2 de enero de 2027.*
