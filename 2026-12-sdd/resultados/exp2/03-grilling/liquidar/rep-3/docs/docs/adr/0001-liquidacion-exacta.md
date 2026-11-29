# La liquidación calcula el mínimo exacto de pagos, con un tope de 24 miembros con saldo

La regla 10 exige el menor número de pagos propuestos, y el algoritmo voraz (el de saldo más negativo paga al de saldo más positivo) a veces propone uno de más. Por eso la liquidación calcula el mínimo exacto: es el número de miembros con saldo distinto de cero menos el mayor número de subgrupos disjuntos cuyos saldos suman cero, y para encontrarlo se prueban combinaciones de miembros con programación dinámica sobre subconjuntos.

Esa programación dinámica cuesta 2ⁿ en tiempo y en memoria, con n los miembros con saldo distinto de cero: con 24 ya tarda unos segundos y guarda unos 16 millones de subconjuntos, y cada miembro más lo duplica. Por eso la liquidación admite como mucho 24 miembros con saldo distinto de cero. Por encima, no propone nada y devuelve el error `No se puede liquidar un grupo con más de 24 miembros con saldo distinto de cero.` Los grupos de la CLI son pequeños (un piso, un viaje, una cena), así que el tope no se alcanza en la práctica, y es mejor un error claro que una espera de minutos o un fallo de memoria.

No sustituir por el voraz para ganar velocidad ni para pasar del tope: rompería la regla 10.
