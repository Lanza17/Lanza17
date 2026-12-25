# Silicio

Circuitos dibujados en ASCII, con demostración. Alguien propone un circuito, puede ser un agente de IA, y la matemática decide si pasa.

```text
a --+
b --)-+
k --)-)-+
    | | +---+
    | +-)--[^]--+
    | | +-------)-+
    | +---------)[&]--+
    |           +-----)-+
    +-----------)-----)[&]--+
    |           +-----)-----)-+
    +-----------------)-----)[^]---------- s
                      |     +-------+
                      +------------[^]---- c
```

Ese dibujo es el programa. Suma tres bits con cinco piezas.

### I · Revisalo vos

No hace falta instalar nada además de Python.

```bash
python verificar.py
```

| Circuito | Piezas | Qué está demostrado |
| --- | --- | --- |
| `sumador` | 5 | Suma bien, y no se puede con menos |
| `multiplicador` | 7 | Multiplica dos números de dos bits, y no se puede con menos |
| `cuatro` | 9 | Cuenta cuántos de cuatro bits están prendidos, y no se puede con menos |
| `contador` | 11 | Cuenta cinco bits. Con sumadores comunes son 12. No está demostrado que 11 sea el mínimo |
| `frase-es`, `frase-en` | 10 y 7 | Calculan cada letra de una frase. No está demostrado que sean mínimos |
| `cifra` | 5 | Cifra una letra con una clave. Sin la clave, el resultado no da ninguna pista |

El mínimo es entre circuitos hechos con piezas de dos entradas, sin contar negaciones aparte. El mínimo del sumador ya era conocido, y no buscamos si el de `cuatro` también; acá están las demostraciones para que las revises. La de `cuatro` tiene 153.839 pasos y pesa 8,7 MB.

### II · Cómo se escribe

| Signo | Significa |
| --- | --- |
| `-` `\|` | Cable |
| `+` | Cables unidos |
| `)` | Cables que se cruzan sin tocarse |
| `[&]` | Las dos entradas: `a*b` |
| `[\|]` | Al menos una: `a + b - a*b` |
| `[^]` | Una sola: `a + b - 2*a*b` |
| `[>]` | La izquierda sin la de arriba: `a*(1 - b)` |

Abajo del dibujo va lo que promete: `afirma 2*c + s = a + b + k`, y `afirma minimo` si no se puede con menos. `afirma secreto k` promete que, sin conocer `k`, la salida no dice nada del mensaje.

### III · Por qué creerle

1. **Hace lo que dice.** Se prueban todos los casos posibles, no una muestra.
2. **No sobra nada.** Se saca cada pieza, de a una. Si el circuito sigue funcionando, no pasa.
3. **No se puede con menos.** La pregunta "¿existe uno más chico?" se convierte en cláusulas lógicas, y `pruebas/` guarda los pasos que las llevan a una contradicción.

4. **No da pistas.** Para la cifra se prueban los 32 mensajes con las 32 claves. Cada mensaje puede dar los 32 resultados, y todos la misma cantidad de veces.

Quien busca no tiene que ser confiable. `buscar.py` usa un programa grande y ajeno para encontrar circuitos y demostraciones; `verificar.py` revisa cada paso sin usar nada de él.

Lo que sí hay que creer: `circuito.py`, que lee el dibujo; `minimo.py`, que escribe las cláusulas; `verificar.py`, y Python. `pruebas.py` compara esa traducción con la fuerza bruta para todas las funciones de tres bits.

### IV · Lo que la cifra promete y lo que no

Es una libreta de un solo uso, no física cuántica ni un invento nuevo. Una computadora cuántica no ayuda a romperla, porque no hay nada que calcular: todas las claves son igual de posibles. Eso vale solo si la clave se elige al azar, tiene el mismo largo que el mensaje, se guarda en secreto y se usa una vez. Tampoco avisa si alguien cambia el texto cifrado.

### V · Llevarlo a un chip

```bash
python circuito.py sumador.zarpa > sumador.v
```

Sale en Verilog, el lenguaje que usan las herramientas de diseño. Con Yosys se confirmó que `sumador`, `multiplicador` y `contador` coinciden con la cuenta escrita en Verilog, y `frase-es` se pudo ubicar en un chip programable iCE40. Todavía no se probó en una placa real.

### English

Circuits drawn in ASCII, with proofs. `python verificar.py` checks every circuit on every input and replays step-by-step proofs that the adder needs 5 gates, the 2-bit multiplier 7 and the 4-bit counter 9. The search tool is not trusted; the checker is small and needs only Python.
