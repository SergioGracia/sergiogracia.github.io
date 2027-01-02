titulo: Estantería
tipo: juguete
estado: en vivo
fecha: 2027-01-01
orden: 2
resumen: Una app Android para que mi hija lleve la cuenta de lo que lee. Gratis, sin cuenta, sin anuncios y sin nadie a quien venderle nada. Montada desde el móvil volviendo de Murcia.
---

::: ficha
Plataforma: Android
Versión: 0.4.0
Interfaz: HTML en WebView
Copia: Drive de Helena
:::

Mi hija quería llevar la cuenta de lo que lee: qué lleva leído, por dónde va, cuánto le ha gustado. Gratis. Las aplicaciones que hay las probamos y no le acabaron de convencer: o piden cuenta y correo, o meten anuncios entre libro y libro, o la estantería es una lista gris de títulos donde todos los libros se llaman igual.

Así que la monté. Estantería es una app Android con una estantería de verdad: lomos de madera y tela, luz de día y de noche, y cada libro se reconoce por la franja de su portada. Dentro hay progreso con marcapáginas, estrellas, fecha de inicio y de fin, un "lo dejé" y reseña opcional. Avisa una vez al día, a la hora que ella elija, con el libro que tiene a medias y la página por la que va. Se añade escaneando el ISBN, y si de un libro no existe portada en ningún sitio se le hace una foto y esa pasa a ser la carátula. La copia va al Drive de su cuenta de Google, en la carpeta privada de la app.

Debajo hay menos de lo que parece: un HTML con los estilos y el código en línea, que el WebView carga tal cual, y un puente en Kotlin con las tres cosas que la web no sabe hacer sola: guardar, avisar y vibrar. Los datos de los libros y las portadas salen de Open Library, sin clave y sin registro.

## Lo que se rompió

Tres cosas, y las tres se ven al usarla, no al programarla.

- **Open Library no dice que no con un 404.** Contesta 200 con un gif de 43 bytes. La etiqueta de imagen se lo cree, no da error y la estantería se queda con un hueco. Y un hueco oscuro no se lee como "falta la portada": se lee como que la app está rota. La regla que salió de ahí: sin portada, tela del color del libro con el título y la autora escritos. Nunca un hueco.
- **El campo de las páginas se comía dígitos.** Guardaba en diferido y reescribía el valor mientras se tecleaba, así que 217 acababa en 27 y no había forma de corregirlo sin pelearse. Ahora solo acepta números y guarda al salir del campo.
- **Drive no acepta PATCH desde HttpURLConnection.** Devuelve "Protocol not supported" y ahí te quedas mirando el log. Se sube con PUT. Y como dos móviles sin conexión pueden tocar el mismo libro, la fusión va por libro con fecha de cambio y una lápida por cada uno borrado, para que ninguno resucite lo que el otro quitó.

## Desde el móvil, volviendo de Murcia

Esto lo monté desde el móvil, volviendo de Murcia. No es una forma de hablar: no abrí el portátil. Editar el HTML, ver el resultado, decidir el lomo, cambiar la luz, pelearme con el aviso. Lo único que no se hace desde un móvil es compilar: cada push lanza un workflow que firma el APK y lo deja en una release, y desde el teléfono se descarga y se instala encima conservando los libros.

Eso es lo que ha cambiado de verdad, y no es una app: es que la app la hace cualquiera en una tarde. Lo he escrito más largo en [Puertas al campo](/blog/2027-01-01-puertas-al-campo.html). Lo que sigue costando es lo otro, lo que no sale en ninguna demo: la portada que no existe, la edición española que no trae el número de páginas, el libro que se quedó a medias en dos móviles, la foto que hay que volver a hacer. Hacerla fue una tarde de coche. Que siga en pie es el resto del trabajo.

No hay anuncios, ni cuenta, ni suscripción, ni un plan de negocio detrás. Y no va a dejar de ser gratis, entre otras cosas porque no hay nada que vender.

*Datos comprobados el 1 de enero de 2027.*
