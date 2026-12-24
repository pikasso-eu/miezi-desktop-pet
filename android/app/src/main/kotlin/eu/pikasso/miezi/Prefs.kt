package eu.pikasso.miezi

import android.content.Context

/**
 * SharedPreferences "miezi" – der Einstellungsdatensatz, den der Plan fuer M5
 * vorsieht (Schluesselstil wie settings.json der Desktop-Versionen).
 * `running` schreibt der Dienst; die App zeigt damit beim Oeffnen den echten Zustand.
 * Die Figurschluessel (character/color/size/floor/topStyle) sind die einzige
 * Wahrheit: Menue an der Katze, Notification und Einstellungen-Seite schreiben
 * hierhin, das Overlay holt sich alles per applySettings() zurueck.
 */
object Prefs {
    private const val FILE = "miezi"
    private fun sp(c: Context) = c.getSharedPreferences(FILE, Context.MODE_PRIVATE)

    fun onboarded(c: Context) = sp(c).getBoolean("onboarded", false)
    fun setOnboarded(c: Context, v: Boolean) = sp(c).edit().putBoolean("onboarded", v).apply()

    fun running(c: Context) = sp(c).getBoolean("running", false)
    fun setRunning(c: Context, v: Boolean) = sp(c).edit().putBoolean("running", v).apply()

    /** Herzschlag des Overlays (elapsedRealtime ms): der Takt klopft jede Sekunde.
     *  Bleibt er aus, ist die Katze tot – auch wenn der running-Flag noch true sagt
     *  (force-stop, ROM-Kill, Neuinstallation lassen keinen onDestroy). */
    fun lastBeat(c: Context) = sp(c).getLong("last_beat", 0L)
    fun setLastBeat(c: Context, v: Long) = sp(c).edit().putLong("last_beat", v).apply()

    fun character(c: Context) = sp(c).getString("character", "schwarz")!!
    fun setCharacter(c: Context, v: String) = sp(c).edit().putString("character", v).apply()

    fun color(c: Context) = sp(c).getString("color", "")!!     // "" = Originalfell
    fun setColor(c: Context, v: String) = sp(c).edit().putString("color", v).apply()

    fun size(c: Context) = sp(c).getString("size", "mittel")!!
    fun setSize(c: Context, v: String) = sp(c).edit().putString("size", v).apply()

    fun floor(c: Context) = sp(c).getString("floor", "bottom")!!
    fun setFloor(c: Context, v: String) = sp(c).edit().putString("floor", v).apply()

    fun topStyle(c: Context) = sp(c).getString("topStyle", "upright")!!
    fun setTopStyle(c: Context, v: String) = sp(c).edit().putString("topStyle", v).apply()

    fun autostart(c: Context) = sp(c).getBoolean("autostart", false)
    fun setAutostart(c: Context, v: Boolean) = sp(c).edit().putBoolean("autostart", v).apply()

    // ---------------------------------------------------------------- Statistik (Gamification)
    // Die Katza zaehlt mit: gelaufene Pixel, Schlaf-Ticks, Streicheleinheiten,
    // Verschopens. Overlay fluenscht alle 5 s und beim hide(); die Einstellungen-Seite zeigt es.
    fun distPx(c: Context) = sp(c).getFloat("dist_px", 0f)
    fun setDistPx(c: Context, v: Float) = sp(c).edit().putFloat("dist_px", v).apply()

    fun sleepTicks(c: Context) = sp(c).getLong("sleep_ticks", 0L)
    fun setSleepTicks(c: Context, v: Long) = sp(c).edit().putLong("sleep_ticks", v).apply()

    fun pets(c: Context) = sp(c).getInt("pets", 0)
    fun setPets(c: Context, v: Int) = sp(c).edit().putInt("pets", v).apply()

    fun drags(c: Context) = sp(c).getInt("drags", 0)
    fun setDrags(c: Context, v: Int) = sp(c).edit().putInt("drags", v).apply()

    // Beginn von Miezis "Leben": beim ersten Anlegen gesetzt, beim Zuruecksetzen neu.
    fun statsSince(c: Context) = sp(c).getLong("stats_since", 0L)
    fun setStatsSince(c: Context, v: Long) = sp(c).edit().putLong("stats_since", v).apply()

    // Zuruecksetzen beginnt das Leben neu – auch das Startdatum rueckt auf heute.
    fun resetStats(c: Context) =
        sp(c).edit().remove("dist_px").remove("sleep_ticks").remove("pets").remove("drags")
            .putLong("stats_since", System.currentTimeMillis()).apply()
}
