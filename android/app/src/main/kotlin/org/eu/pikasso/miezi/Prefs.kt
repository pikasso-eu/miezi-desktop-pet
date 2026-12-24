package org.eu.pikasso.miezi

import android.content.Context

/**
 * SharedPreferences "miezi" – der Einstellungsdatensatz, den der Plan fuer M5
 * vorsieht (Schluesselstil wie settings.json der Desktop-Versionen).
 * Die Figurschluessel (character/color/size/floor/topStyle) sind die einzige
 * Wahrheit: Menue an der Katze, Notification und Einstellungen-Seite schreiben
 * hierhin, das Overlay holt sich alles per applySettings() zurueck.
 *
 * Frueher standen hier auch `running` und `last_beat`. Beides ist fort: der
 * Herzschlag schrieb jede Sekunde die ganze XML-Datei neu (rund 86 000
 * Schreibvorgaenge am Tag), und `running` war nur sein Stellvertreter. Ob die
 * Katze laeuft, weiss jetzt der Dienst selbst im Speicher (MieziService.alive) –
 * nach einem Prozess-Kill ist der Wert von selbst weg, ehrlicher geht es nicht.
 */
object Prefs {
    private const val FILE = "miezi"
    private fun sp(c: Context) = c.getSharedPreferences(FILE, Context.MODE_PRIVATE)

    fun onboarded(c: Context) = sp(c).getBoolean("onboarded", false)
    fun setOnboarded(c: Context, v: Boolean) = sp(c).edit().putBoolean("onboarded", v).apply()

    /** „Kurz verstecken": Wandzeit bis zur Rueckkehr; 0 = nicht versteckt.
     *  Nur die Wunschzeit auf der Platte – ob die Katze gerade sichtbar ist,
     *  entscheidet das Overlay im Speicher (und nach einem Neustart ist sie weg). */
    fun hideUntil(c: Context) = sp(c).getLong("hide_until", 0L)
    fun setHideUntil(c: Context, v: Long) = sp(c).edit().putLong("hide_until", v).apply()

    /** Vollbild-Rueckzug ist eine Einstellung und kommt standardmaessig nicht: eine
     *  App fuellt heute oft den ganzen Bildschirm, und „die Katze ist einfach weg"
     *  ist schwer zu durchschauen. Wer es will, schaltet es an. */
    fun fullscreenHide(c: Context) = sp(c).getBoolean("fullscreen_hide", false)
    fun setFullscreenHide(c: Context, v: Boolean) = sp(c).edit().putBoolean("fullscreen_hide", v).apply()

    fun character(c: Context) = sp(c).getString("character", "schwarz")!!
    fun setCharacter(c: Context, v: String) = sp(c).edit().putString("character", v).apply()

    /** Fellfarbe *eines* Tieres; "" = Originalfell. Jedes Tier traegt seine eigene –
     *  die Katze auf Blau und der Hase in seinem Grau schliessen sich nicht aus. */
    fun color(c: Context, id: String = character(c)) = sp(c).getString("color_$id", "")!!
    fun setColor(c: Context, v: String, id: String = character(c)) =
        sp(c).edit().putString("color_$id", v).apply()

    /** Einmal umziehen: die Farbe, die allen Tieren gemeinsam war, gehoert jetzt dem Tier,
     *  das gerade gewaehlt ist. Laeuft vor dem ersten Lesen, in Aktivitaet und Dienst. */
    fun migrateColourPerAnimal(c: Context) {
        val p = sp(c)
        val alt = p.getString("color", null) ?: return
        if (!p.contains("color_${character(c)}")) p.edit().putString("color_${character(c)}", alt).apply()
        p.edit().remove("color").apply()
    }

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
