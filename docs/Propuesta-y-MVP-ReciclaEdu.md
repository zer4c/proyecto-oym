# ReciclaEdu

## Propuesta de valor del proyecto

**Reto.** ¿Cómo podríamos ayudar a los estudiantes jóvenes de Cochabamba a identificar, clasificar y aprovechar sus residuos de manera sencilla, motivándolos a reciclar mediante el descubrimiento de su valor económico?

ReciclaEdu ayuda a decidir qué hacer con un residuo cotidiano a partir de una foto. El resultado reúne la categoría del material, una orientación para separarlo o reutilizarlo y, cuando corresponde, una estimación en bolivianos. Esa referencia permite valorar si conviene acumular el material y consultar a un recolector antes de venderlo.

| Necesidad | Cómo responde ReciclaEdu |
| --- | --- |
| Mantener limpio y ordenado el lugar donde se vive, estudia o trabaja | Da una indicación práctica para separar el material después de escanearlo. |
| Evitar una clasificación larga o confusa | Usa la cámara o una foto existente para presentar una categoría y una acción concreta. |
| Manejar la duda sobre pilas, envases de limpieza u otros residuos especiales | Muestra la categoría sugerida y orienta al usuario a verificar el material cuando el resultado es incierto. |
| Averiguar si vale la pena guardar botellas, latas, papel o cartón | Muestra el peso y la tarifa de referencia usados para estimar un valor cuando el residuo es aprovechable. |
| Aprender y aprovechar mejor lo que se desecha | Incluye recomendaciones de separación e ideas de reutilización cuando son apropiadas. |

**Propósito.** Concientizar sobre el impacto de los residuos cotidianos y facilitar decisiones responsables que también puedan generar un beneficio económico.

**Misión.** Ofrecer una herramienta fácil de usar desde el celular para identificar residuos, aprender a separarlos y conocer su posible valor.

**Valores.** La concientización ayuda a entender el impacto de lo que botamos. La responsabilidad orienta una separación sostenible y segura. La innovación usa la cámara del celular para resolver una duda cotidiana. La transparencia muestra de dónde sale la estimación económica y cuándo conviene verificar un resultado.

## Producto mínimo viable

**Público de la primera prueba.** Jóvenes estudiantes de Cochabamba. Los hogares y los pequeños comercios son segmentos secundarios para una validación posterior.

| Función | Alcance del MVP |
| --- | --- |
| Entrada | La página pública en español presenta ReciclaEdu. El botón **Conocer el MVP** abre la aplicación para iniciar sesión o crear una cuenta. |
| Escaneo | El usuario sube una foto o captura una imagen con la cámara. También puede subir un video, que se analiza por fotogramas. |
| Resultado | Muestra el residuo identificado, su categoría, la confianza estimada y una recomendación de separación o reutilización cuando corresponde. Las categorías son reciclable, no reciclable, aprovechable, infeccioso y especial. Si el análisis falla, el resultado indica **Sin identificar**. |
| Valor económico | Si el registro es reciclable o aprovechable, el resultado muestra un valor educativo calculado con el peso estimado y una tarifa de referencia. Por ejemplo, 0,50 kg a 3,50 Bs./kg dan 1,75 Bs. El precio efectivo se confirma con el recolector. |
| Historial | El usuario consulta sus propios escaneos y puede volver a leer sus recomendaciones. |
| Administración | El administrador gestiona cuentas, consulta los registros y balances generales, consolida una auditoría y genera un informe PDF. Los dos roles son **Usuario** y **Administrador**. |
| Distribución | La página pública y la app comparten un despliegue web accesible desde el navegador del celular o de la computadora. |

Se dejan para una siguiente etapa la consulta de cotizaciones vigentes por material y zona, el mapa de puntos de entrega, la compraventa, las recompensas y la clasificación continua en vivo. Los dos primeros surgen de las entrevistas. Requieren datos actualizados y acuerdos con actores locales.

**Cómo validar el MVP.** Pedir a estudiantes que escaneen un residuo propio desde el celular y expliquen cómo lo separarían y qué significa el valor mostrado. Observar si completan el escaneo sin ayuda, entienden la recomendación, distinguen una estimación de una oferta de compra y vuelven a usar la herramienta con otro residuo. Las ocho entrevistas aportan señales cualitativas sobre el interés en la propuesta. La prueba de uso debe comprobar si esas intenciones se convierten en acciones.

## Mapa de empatía

### Mateo, estudiante universitario de 20 años

| Dimensión | Observación o hipótesis de la persona |
| --- | --- |
| Piensa y siente | Le importa el medio ambiente y quiere generar ingresos propios. Pierde interés si reciclar le quita demasiado tiempo. |
| Ve | Botellas y latas acumuladas en la universidad, junto con aplicaciones y tutoriales rápidos en redes sociales. |
| Oye | A sus amigos hablar de gastos y a su familia animarlo a buscar ingresos extra. |
| Dice y hace | Guarda latas si sabe que tienen salida. Si desconoce dónde llevarlas, suele botarlas con lo demás. |
| Dolores | Duda sobre qué separar, dispone de poco tiempo y desconoce el valor y los destinos del material. |
| Ganancias | Quiere saber qué hacer con un residuo en pocos pasos, sacar algún dinero extra y sentir que aporta al cuidado ambiental. |

### Perfiles secundarios

| Perfil | Piensa, ve y oye | Dice y hace | Dolores y ganancias |
| --- | --- | --- | --- |
| Doña Carmen, 45 años, responsable del hogar | Le preocupan los envases de limpieza y las pilas. Ve residuos acumulados en su cocina y recibe consejos de familiares o vecinos. | Intenta separar los residuos, pero vuelve a mezclarlos cuando duda o le falta espacio. | Quiere mantener su casa ordenada y saber qué apartar para proteger a su familia. |
| Don Roberto, 35 años, dueño de un kiosco | Cree que las cajas y envases de sus proveedores pueden tener valor. Oye que se venden por kilo. | Apila el cartón y a veces lo entrega sin cobrar para liberar espacio. | Quiere conocer un precio de referencia, encontrar compradores y despejar su local. |

### Lo que aportaron las entrevistas

- **Josue, 21 años.** En casa suelen mezclar los residuos. Le motivan la posibilidad de obtener dinero y saber dónde entregarlos.
- **Nicole, 25 años.** Le cuesta encontrar lugares donde llevar botellas o cartón. Valora la separación, la reutilización y los destinos cercanos.
- **Diego, 23 años.** Tiene poco tiempo y dudas sobre cómo preparar ciertos envases. Le interesan un precio aproximado, información confiable y llevar un registro de lo que acumula.
- **Valeria, 19 años.** En casa cuesta mantener hábitos de separación cuando faltan contenedores e información. Le interesan aprender, encontrar puntos de entrega y recibir algún incentivo.

Los perfiles son arquetipos del proyecto. Las cuatro entrevistas iniciales respaldan el enfoque en reducir la confusión al separar y explorar el valor económico como incentivo. El interés por puntos de entrega aporta una prioridad para la siguiente etapa.

### Entrevistas de validación

Estas entrevistas exploraron el problema, presentaron una solución y preguntaron si las personas la usarían. Durante las conversaciones se plantearon funciones como cotizaciones actualizadas y orientación sobre residuos peligrosos. En el MVP, los importes son referenciales y la clasificación visual brinda una orientación. Las respuestas expresan intención de uso. La prueba del prototipo permitirá observar el uso real.

| Entrevistado y perfil | Fase 1 — Exploración del problema | Fase 2 — Presentación de la solución | Fase 3 — Validación de uso |
| --- | --- | --- | --- |
| **Samiel Marconi**, universitario y usuario frecuente de tecnología y redes sociales | Bota casi todo junto. A veces separa latas, pero abandona porque el proceso le parece confuso y lento, y desconoce dónde llevarlas o cuánto pagan. | Le gustó que la cámara identificara el material y le ahorrara buscar en internet qué plásticos se pueden reciclar. | La descargaría si el escaneo es rápido y muestra cuánto podría ganar. Obtener ingresos extra sin dedicar mucho tiempo sería su motivación. |
| **Adalid Auza**, administrador y responsable de las compras y la limpieza de su hogar | Acumula plástico, botellas y cartón. A veces entrega los materiales al camión de basura para despejar el patio. | Le interesó conocer el valor por kilo y recibir orientación para separar los materiales. Le preocupa aceptar un precio bajo por desconocimiento. | Cree que usaría la herramienta para vender con una referencia y obtener ingresos extra para su hogar. |
| **Andree Cabrera**, estudiante de Ingeniería Civil | Intenta reducir su uso de bolsas. Se confunde con los códigos de los plásticos y encuentra demasiada información cuando busca cómo reciclarlos. | Le pareció práctico escanear el residuo y recibir una indicación clara sin buscar tutoriales. | La usaría para saber qué hacer con el residuo. Conocer su valor y dónde venderlo le daría un motivo adicional para reciclar. |
| **Santiago Vazquez**, trabajador y estudiante de Ingeniería Informática | Separa pilas y envases de lavandina porque le preocupa mezclarlos con la basura común. Le frustra que la recolección pueda volver a mezclar los residuos. | Valoró recibir orientación sobre cómo desechar residuos potencialmente peligrosos para cuidar a su familia y al medio ambiente. | La probaría si una foto le resuelve la duda rápidamente. Conocer el posible valor de otros materiales sería un beneficio adicional. |

En conjunto, estas entrevistas refuerzan tres prioridades para la prueba del MVP. El escaneo debe ser rápido, el resultado debe explicar qué hacer con el residuo y la estimación económica debe mostrar cómo se calculó. Dónde entregar o vender los materiales y cómo consultar precios vigentes siguen siendo preguntas para una siguiente etapa.

## Modelo de negocio

| Bloque | Planteamiento |
| --- | --- |
| Segmentos de clientes | Estudiantes jóvenes de Cochabamba como usuarios iniciales. Hogares y pequeños comerciantes como segmentos de expansión. Universidades, centros educativos y organizaciones ambientales como posibles clientes institucionales. |
| Propuesta de valor | Orientación visual para separar y aprovechar residuos, con aprendizaje práctico y una estimación económica transparente. |
| Canales | Página pública, app web móvil y difusión en universidades, ferias y programas de reciclaje. |
| Relación con usuarios | Autoservicio con instrucciones breves e historial personal. Pruebas guiadas con estudiantes durante el piloto. |
| Fuentes de ingreso | Acceso gratuito al piloto. Hipótesis futuras de convenios para educación ambiental, talleres y reportes para instituciones. |
| Recursos clave | Aplicación, servicio de clasificación visual, material educativo, datos de referencia y soporte técnico. |
| Actividades clave | Validar resultados, mantener la aplicación y sus referencias, y probar la experiencia móvil con estudiantes. |
| Socios clave | Universidades, centros de acopio, recolectores y organizaciones ambientales de Cochabamba como aliados potenciales. |
| Estructura de costos | Alojamiento, almacenamiento de imágenes, consultas al servicio de IA, mantenimiento y actividades del piloto. |

El ingreso que puede obtener el usuario depende de vender el material por su cuenta. La sostenibilidad de ReciclaEdu se validaría mediante convenios y servicios institucionales.

## Frase de Marta Falcón

> Ayudamos a estudiantes jóvenes de Cochabamba que quieren reciclar a identificar y separar sus residuos con una foto, para que aprendan a reutilizarlos y descubran cuánto podrían valer.

Formulación propia de ReciclaEdu, inspirada en el método de Marta Falcón para expresar la propuesta de valor de un servicio. [Cómo hacer una propuesta de valor para crear un servicio diferente](https://martafalcon.com/propuesta-de-valor-para-crear-un-servicio-diferente/)

## Elevator pitch

¿Cuántas botellas o latas botamos porque tenemos prisa o porque simplemente no sabemos dónde van? Con ReciclaEdu queremos que los estudiantes de Cochabamba puedan resolver esa duda desde su celular. Tomas una foto y la aplicación te orienta sobre cómo separar el residuo, cómo reutilizarlo si es posible y cuánto podría valer cuando es aprovechable. Así puedes aprender mientras reciclas y decidir qué materiales vale la pena guardar. Buscamos estudiantes, universidades y recolectores que nos ayuden a probar la aplicación y mejorar sus referencias locales. ¿Nos ayudas a probar ReciclaEdu con tu primer residuo?
