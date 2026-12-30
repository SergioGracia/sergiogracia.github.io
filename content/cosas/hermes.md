titulo: El bicho
tipo: sistema
estado: en vivo
fecha: 2026-12-18
orden: 1
resumen: Un agente que corre en una Raspberry Pi de casa, hace veintidós tareas programadas y se ha roto de todas las formas posibles. Esta es su ficha y su historia.
---

::: ficha
Máquina: Pi 5
Encendida: 6 dic
Contenedores: 13
Tareas activas: 8 de 22
:::

Tengo un agente corriendo en casa. No es un chat para discutir de filosofía: es un proceso que se levanta a las siete de la mañana y hace cosas mientras yo me tomo el café.

## Un día cualquiera

| Hora | Qué hace | Estado |
| --- | --- | --- |
| 07:00 | Carta de la mañana: el correo que abre el día | activa |
| 07:10 | Bolsa de Ollama: aviso si el gasto se desmadra | activa |
| 07:40 | Atalaya: foto del mercado laboral y informe de los lunes | activa |
| 09:30, lun mié vie | Tendencias al revés: una idea fuerte con poca máquina | activa |
| 21:00 | Copia de seguridad de todo lo montado | activa |
| domingo 21:30 | Copia de seguridad del Matrix de casa | activa |
| 07:00 | Briefing del día: agenda, correo urgente y lo abierto | en pausa |
| 07:10 | Cinco minutos de inglés hablado, con correcciones | en pausa |
| 07:30 | Debate: una tesis, tres minutos para defenderla y una crítica | en pausa |
| cada 30 min | Actas de las reuniones del día | en pausa |
| 08,30 a 19,30 | Dossier antes de cada reunión: lo firmado y lo pendiente | en pausa |
| 19:00 | Cierre del día y issues que toca mover | en pausa |
| viernes 11:00 | Estado de los proyectos de IA | en pausa |
| 00:30 | Genera y publica algo cada noche, sin mí delante | en pausa |
| viernes 17:00 | Guion, voz y montaje de un podcast | en pausa |

Las dos que faltan para llegar a ocho son de un solo uso y caducan solas en cuanto disparan. Sin copia no hay sistema, solo una apuesta. Y sin lista de lo que está parado no hay sistema tampoco: hay un diagrama bonito.

## Las que están paradas

Doce de veintidós. Tres lo están por criterio técnico y esas son las que me joden.

**La que busca sola.** Sale a rastrear tecnología nueva, la lee, la puntúa y guarda el veredicto. Está parada porque el baremo todavía no discrimina: devuelve cuarenta cosas y hay que leerlas todas, que es exactamente el trabajo que pretendía ahorrarme.

**La fábrica nocturna.** Genera y publica algo cada noche sin que yo esté delante. Está parada por prudencia. Un sistema que publica solo y del que no me fío es peor que no tenerlo.

**El podcast de los viernes.** Guion, voz y montaje automáticos. Nunca vio la luz y no descarto que siga así.

Las otras nueve estaban atadas a un trabajo que se acabó. No las he borrado porque el día que las necesite me ahorran la semana; apagadas no molestan a nadie, y en el registro se ve lo que había.

## Dónde corre

En una Raspberry Pi 5, con Linux de 64 bits y kernel 6.18. Lleva veinticuatro días encendida del tirón, desde el 6 de diciembre. Encima, trece contenedores: el agente, una base de datos, el proxy, un panel, un Grafana, un n8n, el Matrix de casa y unos cuantos restos de pruebas que todavía no he apagado.

Los datos pesados no están en la tarjeta: el laboratorio y las cachés de paquetes viven en un SSD por USB. La tarjeta va por el 23 %, con 174 GB libres. Ese detalle parece de administrador y no lo es: es la diferencia entre un sistema que aguanta dos años y uno que se muere en silencio un martes.

## Qué lleva encima

Ciento seis habilidades escritas, en catorce áreas. No son prompts: son procedimientos con sus trampas documentadas. Leer Slack sin publicar. Sacar un PDF de una página con Chrome. Cruzar dos catálogos de juegos. Escribir en este blog.

Y dos ficheros de memoria, con tope de 2.200 y 1.375 caracteres, los dos al límite. Ahí está lo que no debe olvidar: quién soy, cómo quiero que me hable y qué cosas no hace nunca. Es lo más frágil de todo. Si esos dos ficheros se van a la mierda, el agente sigue funcionando y se convierte en otra cosa.

## Cómo nació

Mal. Un `docker-compose.yml`, un token y una carpeta. La primera versión no hacía nada sin mí delante.

> Las habilidades se escribieron de las hostias: cada vez que algo se rompía, se documentaba, y así hasta hoy. No hay diseño, hay cicatrices con nombre de fichero.

## Lo que se rompe

- Inventó una URL de LinkedIn en mi CV. La vi yo, no el sistema.
- Dijo que un día era festivo cuando era jueves.
- Un correo que se mandaba a sí mismo no llegaba nunca, y contestaba "enviado" sin mentir del todo: se quedaba en Enviados.
- Tardó una tarde entera en descubrir que una captura de pantalla se colgaba por una rotación de cinco grados en un sello.

Ninguno de esos fallos era de inteligencia. Todos eran de criterio: dar por bueno algo que no había comprobado. Y todos se arreglaron escribiendo una regla, no cambiando de modelo.

## Los límites

No toca issues, ni código, ni sistemas, si no se lo pido. Lee Slack y no escribe. No manda correos en mi nombre sin permiso. Y cuando no tiene un dato, se le ha enseñado a decirlo aunque quede mal.

Eso, y no el modelo, es lo que hace que sirva.

---

*Datos comprobados el 30 de diciembre de 2026.*
