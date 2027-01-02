titulo: Estantería
tipo: juguete
estado: en vivo
fecha: 2027-01-01
orden: 2
resumen: Una app Android para que mi hija lleve la cuenta de lo que lee. Gratis, sin cuenta y sin anuncios. Montada en el tren, volviendo de Murcia.
---

::: ficha
Plataforma: Android
Versión: 0.4.0
Interfaz: HTML en WebView
Copia: Drive de Helena
:::

Las aplicaciones para llevar la cuenta de los libros están pensadas para quien quiere una estadística, no una estantería. Lo probamos con mi hija y ninguna cuajó.

Unas pedían cuenta y correo antes de enseñarte nada. En otras, entre el libro que acababas de terminar y el siguiente, había un anuncio. Y todas acababan pareciéndose en lo mismo: una lista de títulos donde los libros se llaman igual y ninguno tiene lomo.

Así que la monté para ella. Al abrirla lo primero que aparece es el libro que tiene entre manos, con la portada, la página en la que va y el porcentaje que le queda. Más abajo está la estantería, con lomos de madera y tela que se reconocen por la franja de la portada, y la luz cambia según la hora que sea en el móvil. Cada libro guarda sus estrellas, la fecha de inicio y la de fin, un "lo dejé" para los que no termina y una reseña si le apetece escribirla. Una vez al día le llega un aviso con la página donde se quedó, a la hora que ella eligió.

![La pantalla de entrada: el libro que está leyendo con su progreso, el aviso de las 20:30 y la estantería](/img/estanteria-movil.jpg "movil")

Por dentro hay menos de lo que parece. La interfaz entera es un HTML con los estilos y el código en línea, y el WebView lo carga tal cual; el puente en Kotlin solo resuelve lo que la web no sabe hacer sola, que es guardar, avisar y vibrar. Los datos salen de Open Library, que no pide clave. Se añade escaneando el ISBN, y si de un libro no existe portada en ningún sitio se le hace una foto y esa pasa a ser la carátula. La copia se va al Drive de su cuenta de Google, en la carpeta privada de la app.

## Lo que se rompió

- **Open Library no dice que no con un 404.** Contesta 200 con un gif de 43 bytes, la etiqueta de imagen se lo cree y en la estantería queda un hueco. Y un hueco no se lee como "falta la portada": se lee como que la app está rota. Desde entonces, cuando no hay portada pinto la tela del color del libro con el título y la autora, que queda peor que una foto y muchísimo mejor que un agujero.
- **El campo de las páginas se comía dígitos.** Guardaba en diferido y reescribía el valor mientras se tecleaba, así que 217 se quedaba en 27. Ahora acepta solo números y guarda al salir del campo.
- **Drive no acepta PATCH desde HttpURLConnection** y contesta "Protocol not supported". Se sube con PUT. Y como dos móviles sin conexión pueden tocar el mismo libro, la fusión va libro a libro con la fecha del último cambio y una lápida por cada uno borrado, para que ninguno resucite lo que el otro quitó.

## En el tren, volviendo de Murcia

Todo esto lo hice en el tren, volviendo de Murcia, sin abrir el portátil. Editar el HTML, mirarlo, cambiar el lomo, la luz, pelearme con el aviso hasta que sonó a la hora correcta. Compilar sí pide una máquina, y ahí está el truco: cada push lanza un workflow que firma el APK y lo deja en una release, así que desde el móvil se descarga y se instala encima sin perder los libros.

Que alguien monte una app así durante un viaje dice bastante del momento en que estamos, y de eso escribí largo en [Puertas al campo](/blog/2027-01-01-puertas-al-campo.html). La tarde del tren sirvió para ponerla en pie. El resto del tiempo se ha ido en lo que no sale en ninguna demo: la portada que no existe, la edición española sin número de páginas, el libro que se quedó a medias en dos móviles.

Helena la usa todos los días. No va a dejar de ser gratis, entre otras cosas porque detrás no hay nada que vender.

*Datos comprobados el 1 de enero de 2027.*
