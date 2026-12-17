titulo: Las dos apps
fecha: 2026-11-26
resumen: Tres días buscando el fallo en un bot, y el fallo estaba en otro bot. Dos aplicaciones de Slack con el mismo comando registrado.
---

Durante tres días, uno de los dos bots de slack que estan en desarrollo para interconectar con la plataforma de IA interna dejó de responder a un comando "slash" (Ya sabéis, la barra. Ej: "/patatas").

El token era correcto, el socket estaba aparentemente bien conectado, no habia problema con los permisos... revisé lo evidente, lo no evidente y lo invidente. Y luego otra vez. Y otra. He llegado a soñar con cadenas de texto que comienza por "xob-" ....

Pues atiende: el problema no estaba en el bot... estaba en otro bot.

Dos aplicaciones de Slack tenían registrado el mismo comando. Y Slack no reparte, sino que elige una. La otra lo recibe y te ignora.

No errors. No logs. No warnings. Nada. Cero. 0.

Si el (no) problema ya era de por sí ridículo, la forma de detectarlo fué tres cuartos de lo mismo: registré un comando nuevo bastante malsonante donde volqué toda la rabia del mundo; le dí unas instrucciones muy concretas a la plataforma de IA de que, al recibirlo, debería DESTROZAR mi autoestima de la forma más cruel que el modelo que tuviera activo en ese momento (menos mal que para tonterías tiro de modelos baratos) pudiera generar. Y bingo: el comando funcionó y los bots (los 2) empezaron a insultarme como nadie lo ha hecho en mi vida... o al menos que yo sea consciente.

3 días buscando se arreglaron en 3 minutos. Las piezas funcionaban perfectas, impolutas... pero fallaba la relación entre ellas.

A veces un sistema no se rompe donde lo estás mirando.

Necesito dormir.
