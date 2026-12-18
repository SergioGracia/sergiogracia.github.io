titulo: El bicho
tipo: sistema
estado: en vivo
fecha: 2026-12-18
orden: 1
resumen: Un agente que corre en una Raspberry Pi de casa, hace diecinueve tareas programadas y se ha roto de todas las formas posibles. Esta es su ficha y su historia.
---

::: ficha
Máquina: Pi 5
Encendido: 12 días
Contenedores: 9
Tareas activas: 14 de 19
:::

Tengo un agente corriendo en casa. No es un chat para discutir de filosofía: es un proceso que se levanta a las siete de la mañana y hace cosas mientras yo me tomo el café.

## Un día cualquiera

| Hora | Qué hace | Estado |
| --- | --- | --- |
| 07:00 | Briefing del día: agenda, correo urgente y lo que quedó abierto | activa |
| 07:10 | Cinco minutos de inglés hablado, con correcciones | activa |
| 07:30 | Debate: una tesis, tres minutos para defenderla y una crítica | activa |
| 08:00 | Sale a rastrear tecnología y la puntúa contra un baremo | apagada |
| cada 30 min | Actas de las reuniones del día | activa |
| 08,30 a 19,30 | Dossier antes de cada reunión: lo firmado y lo pendiente | activa |
| 19:00 | Cierre del día y issues que toca mover | activa |
| 21:00 | Copia de seguridad de todo lo montado | activa |
| viernes 11:00 | Estado de los proyectos de IA | activa |
| 00:30 | Genera y publica algo cada noche, sin mí delante | apagada |
| viernes 17:00 | Guion, voz y montaje de un podcast | apagada |

Sin copia no hay sistema, solo una apuesta. Y sin lista de lo que está apagado no hay sistema tampoco: hay un diagrama bonito.

## Las cinco apagadas

Tres tienen nombre y son las que más me joden tener paradas.

**La que busca sola.** Sale a rastrear tecnología nueva, la lee, la puntúa y guarda el veredicto. Está apagada porque el baremo todavía no discrimina: devuelve cuarenta cosas y hay que leerlas todas, que es exactamente el trabajo que pretendía ahorrarme.

**La fábrica nocturna.** Genera y publica algo cada noche sin que yo esté delante. Está apagada por prudencia. Un sistema que publica solo y del que no me fío es peor que no tenerlo.

**El podcast de los viernes.** Guion, voz y montaje automáticos. Nunca vio la luz y no descarto que siga así.

Las otras dos son recordatorios que ya caducaron y que debería borrar.

## Dónde corre

En una Raspberry Pi 5, con Linux de 64 bits y kernel 6.18. Lleva doce días encendida del tirón. Encima, nueve contenedores: el agente, una base de datos, un proxy, un panel, un Grafana, un n8n, un túnel y dos que son restos de pruebas que todavía no he apagado.

Los datos pesados no están en la tarjeta: el laboratorio y las cachés de paquetes viven en un SSD por USB. La tarjeta va por el 23 %, con 175 GB libres. Ese detalle parece de administrador y no lo es: es la diferencia entre un sistema que aguanta dos años y uno que se muere en silencio un martes.

## Qué lleva encima

Ciento seis habilidades escritas, en doce áreas. No son prompts: son procedimientos con sus trampas documentadas. Leer Slack sin publicar. Sacar un PDF de una página con Chrome. Cruzar dos catálogos de juegos. Escribir en este blog.

Y dos ficheros de memoria, de 2.196 y 1.382 caracteres. Ahí está lo que no debe olvidar: quién soy, cómo quiero que me hable y qué cosas no hace nunca. Es lo más frágil de todo. Si esos dos ficheros se van a la mierda, el agente sigue funcionando y se convierte en otra cosa.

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
