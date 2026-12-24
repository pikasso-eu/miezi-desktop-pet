package org.eu.pikasso.miezi

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.os.IBinder
import android.provider.Settings
import java.text.DateFormat
import java.util.Date

/**
 * Frontdienst, der die Katze traegt: meldet sich still, haelt sich per START_STICKY
 * am Leben und reicht die Aktionen der Meldung an das Overlay weiter.
 *
 * Neu (Review A.3-3): ob die Katze laeuft, steht nicht mehr in den Prefs, sondern
 * hier im Speicher. Activity und Dienst laufen im selben Prozess, also ist
 * `MieziService.alive` die ehrliche Antwort – und nach einem Prozess-Kill ist der
 * Wert von selbst weg. Der fruehere Herzschlag schrieb dafuer jede Sekunde eine
 * XML-Datei auf die Platte.
 */
class MieziService : Service() {

    private var overlay: MieziOverlay? = null
    private val timeFmt: DateFormat = DateFormat.getTimeInstance(DateFormat.SHORT)

    override fun onCreate() {
        super.onCreate()
        // Autostart nach Neustart laeuft ohne die Aktivitaet an – und die Katze will ihr
        // Fell sofort in der Farbe *ihres* Tieres zeigen, nicht das Original.
        Prefs.migrateColourPerAnimal(this)
        val nm = getSystemService(NotificationManager::class.java)
        // Der Kanal heisst jetzt "miezi.v2". Der alte "miezi" liegt auf LOW, und daran
        // ist nichts mehr zu drehen: createNotificationChannel aktualisiert nach der
        // Anlage nur Name, Beschreibung und Gruppe – Importance und Sound bleiben, wie
        // sie beim ersten Start gesetzt wurden. Auf einem Geraet, das die alte Fassung
        // kennt, waere die Statusleiste also leer geblieben. Geloeschte Kanal-IDs stellt
        // Android nicht wieder her, darum hilft nur eine neue; der alte wird weggeraeumt.
        nm.deleteNotificationChannel(LEGACY_CHANNEL_ID)
        // DEFAULT, nicht LOW: erst ab dieser Stufe zeichnet Android ein Icon in die
        // Statusleiste, und die sitzende Katze mit dem Herz ist der ganze Witz – auf dem
        // Schirm neben der Uhr ist sie zu sehen, nicht erst im ausgezogenen Schatten.
        // Den Ton nimmt der Kanal darum ausdruecklich weg, ebenso vibrieren und das
        // Foegerpunkt-Abzeichen: die Meldung bleibt so still wie vorher, nur sichtbar.
        nm.createNotificationChannel(
            NotificationChannel(CHANNEL_ID, getString(R.string.notification_channel),
                                NotificationManager.IMPORTANCE_DEFAULT).apply {
                setSound(null, null)
                enableVibration(false)
                setShowBadge(false)
            }
        )    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        // Erst melde, dann handle: jede startForegroundService()-Anlieferung muss
        // startForeground() sehen, egal welche Aktion sie traegt – Android 16 wirft
        // sonst ForegroundServiceDidNotStartInTimeException (gestuerzt hat es beim
        // Stoppen, erwischt haette es auch ACTION_SETTINGS von der neuen Seite).
        startForeground(NOTIFICATION_ID, buildNotification())
        if (intent?.action == ACTION_STOP) {
            overlay?.hide()
            overlay = null
            alive = false
            stopSelf()
            return START_NOT_STICKY
        }
        alive = true                          // die App zeigt beim Oeffnen den echten Zustand
        // Jede Aktion will eine lebende Katze: waere der Dienst z. B. nach App-Update
        // neu hochgekommen, haette ein ACTION_STATS sonst nur die Meldung getragen.
        if (overlay == null && Settings.canDrawOverlays(this)) {
            overlay = MieziOverlay(this) { refreshNotification() }.also { it.show() }
        }
        when (intent?.action) {
            ACTION_SLEEP    -> overlay?.forceSleep()
            ACTION_FLOOR    -> overlay?.toggleFloor()
            ACTION_STATS    -> overlay?.reloadStats()     // Zaehler zurueckgesetzt – Speicher neu einlesen
            ACTION_HIDE     -> overlay?.hideFor(HIDE_MINUTES)   // Meldung: „versteckt bis …"
            ACTION_SHOW     -> overlay?.showAgain()              // vorzeitig zurueck
            ACTION_SETTINGS -> overlay?.applySettings()   // Einstellungen-Seite hat in die Prefs geschrieben
        }
        // Nach Figuren-, Farb- oder Verstecken-Aenderung heisst die Meldung anders.
        if (intent?.action == ACTION_SETTINGS || intent?.action == ACTION_HIDE ||
            intent?.action == ACTION_SHOW) refreshNotification()
        return START_STICKY
    }

    /** Neue Meldung bauen und dem laufenden Frontdienst geben (Tiername, versteckt/zeigen). */
    private fun refreshNotification() {
        try {
            startForeground(NOTIFICATION_ID, buildNotification())
        } catch (e: Exception) {
            MieziLog.warn("notification refresh", e)
        }
    }

    /** Die Zeile unter dem App-Namen: wer laeuft, und bis wann sie sich versteckt hat. */
    private fun statusText(): String {
        val who = MieziUi.charName(this, Prefs.character(this))
        val until = Prefs.hideUntil(this)
        return if (until > System.currentTimeMillis())
            getString(R.string.notification_hidden, who, timeFmt.format(Date(until)))
        else
            getString(R.string.notification_running, who)
    }

    private fun buildNotification(): Notification {
        fun serviceAction(action: String, requestCode: Int) =
            android.app.PendingIntent.getService(this, requestCode,
                Intent(this, MieziService::class.java).setAction(action),
                android.app.PendingIntent.FLAG_IMMUTABLE)

        fun action(labelRes: Int, action: String, requestCode: Int) = Notification.Action.Builder(
            null, getString(labelRes), serviceAction(action, requestCode)).build()

        // Tippen auf die Meldung oeffnet die App – der Text verspricht schliesslich etwas.
        val open = android.app.PendingIntent.getActivity(
            this, REQ_OPEN,
            Intent(this, MainActivity::class.java)
                .addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP),
            android.app.PendingIntent.FLAG_IMMUTABLE)

        return Notification.Builder(this, CHANNEL_ID)
            .setContentTitle(getString(R.string.app_name))
            .setContentText(statusText())
            .setSmallIcon(R.drawable.ic_stat_miezi)   // eigene Silhouette statt Android-Standard-i
            .setContentIntent(open)
            .setOngoing(true)
            .addAction(action(R.string.notification_sleep, ACTION_SLEEP, 1))
            .addAction(action(R.string.notification_floor, ACTION_FLOOR, 2))
            .addAction(action(R.string.notification_stop, ACTION_STOP, 0))
            // Vierte Aktion: im eingeklappten Streifen zeigt Android nur drei, zum
            // Verstecken gehoert die Meldung aber aufgezogen – oder man nimmt das
            // Katzenmenue. Ist sie schon versteckt, wird dieselbe Stelle zum „zurueck".
            .addAction(if (Prefs.hideUntil(this) > System.currentTimeMillis())
                           action(R.string.menu_show, ACTION_SHOW, 5)
                       else action(R.string.notification_hide, ACTION_HIDE, 4))
            .build()
    }

    override fun onDestroy() {
        overlay?.hide()
        overlay = null
        alive = false
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        const val ACTION_STOP = "org.eu.pikasso.miezi.STOP"
        const val ACTION_SLEEP = "org.eu.pikasso.miezi.SLEEP"
        const val ACTION_FLOOR = "org.eu.pikasso.miezi.FLOOR"
        const val ACTION_SETTINGS = "org.eu.pikasso.miezi.SETTINGS"
        const val ACTION_STATS = "org.eu.pikasso.miezi.STATS"
        const val ACTION_HIDE = "org.eu.pikasso.miezi.HIDE"
        const val ACTION_SHOW = "org.eu.pikasso.miezi.SHOW"

        /** Dauer des „Kurz verstecken"-Knopfs in der Meldungsleiste. */
        const val HIDE_MINUTES = 15

        /** Laeuft die Katze? Einzige Wahrheit, und die App muss dafuer nichts lesen.
         *  Der Dienst setzt sie, die App darf sie beim Start wuenschen (bis der Dienst
         *  die Antwort hat). Nach einem Prozess-Kill ist der Wert per Definition weg. */
        @Volatile
        var alive = false

        private const val CHANNEL_ID = "miezi.v2"
        private const val LEGACY_CHANNEL_ID = "miezi"     // vor dem Statusleisten-Icon
        private const val NOTIFICATION_ID = 1
        private const val REQ_OPEN = 3
    }
}
