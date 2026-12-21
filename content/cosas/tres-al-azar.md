titulo: Tres al azar
tipo: juguete
estado: prototipo
fecha: 2026-12-21
orden: 10
resumen: Das una ciudad y una rareza, y te devuelve tres sitios que no conocías. Sin fotos, sin estrellas y sin nadie opinando.
---

La idea es simple y va contra todo lo que hace una app de recomendaciones: no puntúa nada.

Eliges una ciudad y una condición rara (fuentes, miradores, jardines, relojes), y salen tres sitios al azar de OpenStreetMap que cumplen eso. Ni foto, ni nota, ni reseña, ni "los diez mejores". Tres nombres con su dirección, y un botón para decir que has ido.

## Cómo funciona

- **Sin servidor y sin cuentas.** El navegador pregunta directamente a OpenStreetMap. Aquí no se guarda nada.
- **Tu historial vive en la URL.** Cada vez que pulsas "he ido", el enlace crece y ese sitio deja de salirte. Si guardas el enlace, conservas el historial. Si lo borras, desaparece: no hay copia en ningún sitio.
- **La tirada es reproducible.** El enlace lleva la semilla, así que dos personas con la misma URL ven exactamente los mismos tres sitios.

Pruébalo: [tres al azar](/tres-al-azar/)
