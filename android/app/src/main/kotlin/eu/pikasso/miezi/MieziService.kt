package eu.pikasso.miezi

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.os.IBinder

/**
 * Frontdienst, der die Katze traegt – Geruest-Stand: laeuft, meldet sich still,
 * haelt sich per START_STICKY am Leben. Ab M2 kommt hier das Overlay-View
 * (TYPE_APPLICATION_OVERLAY, Groesse = Sprite-Rahmen, Bewegung per updateViewLayout)
 * dazu, ab M3 die 50-ms-Tick-Schleife aus PetEngine (Port von Pet._tick).
 */
class MieziService : Service() {

    private var overlay: MieziOverlay? = null

    override fun onCreate() {
        super.onCreate()
        val nm = getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(
            NotificationChannel(CHANNEL_ID, getString(R.string.notification_channel),
                                NotificationManager.IMPORTANCE_LOW)
        )
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        // Erst melde, dann handle: jede startForegroundService()-Anlieferung muss
        // startForeground() sehen, egal welche Aktion sie traegt – Android 16 wirft
        // sonst ForegroundServiceDidNotStartInTimeException (gestuerzt hat es beim
        // Stoppen, erwischt haette es auch ACTION_SETTINGS von der neuen Seite).
        startForeground(NOTIFICATION_ID, buildNotification())
        if (intent?.action == ACTION_STOP) {
            overlay?.hide()
            overlay = null
            Prefs.setRunning(this, false)
            stopSelf()
            return START_NOT_STICKY
        }
        Prefs.setRunning(this, true)            // die App zeigt beim Oeffnen den echten Zustand
        // Jede Aktion will eine lebende Katze: waere der Dienst z. B. nach App-Update
        // neu hochgekommen, haette ein ACTION_STATS sonst nur die Meldung getragen.
        if (overlay == null && android.provider.Settings.canDrawOverlays(this)) {
            overlay = MieziOverlay(this).also { it.show() }
        }
        when (intent?.action) {
            ACTION_SLEEP    -> overlay?.forceSleep()
            ACTION_FLOOR    -> overlay?.toggleFloor()
            ACTION_SETTINGS -> overlay?.applySettings()   // Einstellungen-Seite hat in die Prefs geschrieben
            ACTION_STATS    -> overlay?.reloadStats()     // Zaehler zurueckgesetzt – Speicher neu einlesen
        }
        return START_STICKY
    }

    private fun buildNotification(): Notification {
        val stop = Intent(this, MieziService::class.java).setAction(ACTION_STOP)
        val stopAction = Notification.Action.Builder(
            null, getString(R.string.notification_stop),
            android.app.PendingIntent.getService(this, 0, stop,
                                                android.app.PendingIntent.FLAG_IMMUTABLE)
        ).build()
        val sleep = Intent(this, MieziService::class.java).setAction(ACTION_SLEEP)
        val sleepAction = Notification.Action.Builder(
            null, getString(R.string.notification_sleep),
            android.app.PendingIntent.getService(this, 1, sleep,
                                                android.app.PendingIntent.FLAG_IMMUTABLE)
        ).build()
        val floor = Intent(this, MieziService::class.java).setAction(ACTION_FLOOR)
        val floorAction = Notification.Action.Builder(
            null, getString(R.string.notification_floor),
            android.app.PendingIntent.getService(this, 2, floor,
                                                android.app.PendingIntent.FLAG_IMMUTABLE)
        ).build()
        return Notification.Builder(this, CHANNEL_ID)
            .setContentTitle(getString(R.string.app_name))
            .setContentText(getString(R.string.notification_running,
                    MieziUi.charName(this, Prefs.character(this))))
            .setSmallIcon(R.drawable.ic_stat_miezi)   // eigene Silhouette statt Android-Standard-i
            .setOngoing(true)
            .addAction(sleepAction)
            .addAction(floorAction)
            .addAction(stopAction)
            .build()
    }

    override fun onDestroy() {
        overlay?.hide()
        overlay = null
        Prefs.setRunning(this, false)
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        const val ACTION_STOP = "eu.pikasso.miezi.STOP"
        const val ACTION_SLEEP = "eu.pikasso.miezi.SLEEP"
        const val ACTION_FLOOR = "eu.pikasso.miezi.FLOOR"
        const val ACTION_SETTINGS = "eu.pikasso.miezi.SETTINGS"
        const val ACTION_STATS = "eu.pikasso.miezi.STATS"
        private const val CHANNEL_ID = "miezi"
        private const val NOTIFICATION_ID = 1
    }
}
