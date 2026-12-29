# Formato de una transacción de Bitcoin

Pseudocódigo de la estructura, no es código ejecutable.

```text
Transaction {
    version: int32,  // Versión del formato de transacción. Permite futuras actualizaciones del protocolo.

    inputs: [        // Lista de entradas. Cada entrada consume un output anterior.
        {
            prev_tx_id: hash,            // ID (hash) de la transacción anterior de donde proviene el BTC.
            prev_output_index: int,      // Índice del output dentro de esa transacción anterior.
            scriptSig: script,           // Script de desbloqueo: contiene firma(s) y clave(s) pública(s).
            sequence: int                // Número usado para reemplazo de transacciones (opcionalmente usado en nLockTime).
        }
    ],

    outputs: [       // Lista de salidas. Define a quién se envía y cuánto.
        {
            value: int (satoshis),       // Monto en satoshis (1 BTC = 100,000,000 satoshis).
            scriptPubKey: script         // Script de bloqueo: especifica las condiciones para gastar este output.
        }
    ],

    locktime: int    // Define cuándo esta transacción puede ser añadida a un bloque (por altura o por timestamp).
}
```
