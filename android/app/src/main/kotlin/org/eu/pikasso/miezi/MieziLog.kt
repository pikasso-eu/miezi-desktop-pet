package org.eu.pikasso.miezi

import android.util.Log
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * Fehler bleiben sichtbar, aber lokal.
 *
 * Vorher: `catch (_: Exception) {}` – lief auf einem Gerät etwas schief, merkte es
 * niemand, nicht einmal Logcat. Jetzt: jede Ausnahmereiche Stelle meldet hierher,
 * Logcat sieht den Stapel, und die letzten 50 Zeilen bleiben im Speicher liegen.
 * Aus dem Info-Dialog lassen sie sich in die Support-Mail kopieren – ohne
 * Netzwerk, ohne Drittanbieter, also auch datenschutzfrei (Plan Kap. „log_error").
 */
object MieziLog {
    private const val TAG = "Miezi"
    private const val MAX = 50

    private val lines = ArrayDeque<String>()
    private val clock = SimpleDateFormat("MM-dd HH:mm:ss", Locale.US)

    /** Laufzeit-Ausnahme: Logcat mit Stapel + eine Zeile im Ringpuffer. */
    fun warn(where: String, t: Throwable) {
        Log.w(TAG, "$where: ${t::class.java.simpleName}: ${t.message}", t)
        add("$where: ${t::class.java.simpleName}: ${t.message}")
    }

    /** Kein Fehler, aber eine Meldung wert (etwa „Dialog ohne Browser abgebrochen"). */
    fun warn(where: String, detail: String) {
        Log.w(TAG, "$where: $detail")
        add("$where: $detail")
    }

    /** Sehr kurze Zustandszeilen (Insets, Takt) – nur Logcat, nicht im Puffer. */
    fun debug(msg: String) = Log.v(TAG, msg)

    private fun add(line: String) {
        synchronized(lines) {
            lines.addLast("${clock.format(Date())} $line")
            while (lines.size > MAX) lines.removeFirst()
        }
    }

    fun isEmpty(): Boolean = synchronized(lines) { lines.isEmpty() }

    /** Der ganze Puffer als Text – für „Interne Meldungen kopieren". */
    fun report(): String = synchronized(lines) { lines.joinToString("\n") }
}
