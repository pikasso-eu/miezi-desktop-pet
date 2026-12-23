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
        if (intent?.action == ACTION_STOP) {
            overlay?.hide()
            overlay = null
            stopSelf()
            return START_NOT_STICKY
        }
        if (intent?.action == ACTION_SLEEP) {
            overlay?.forceSleep()
            return START_STICKY
        }
        if (intent?.action == ACTION_FLOOR) {
            overlay?.toggleFloor()
            return START_STICKY
        }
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
        val notification: Notification = Notification.Builder(this, CHANNEL_ID)
            .setContentTitle(getString(R.string.app_name))
            .setContentText(getString(R.string.notification_running))
            .setSmallIcon(android.R.drawable.ic_dialog_info) // Launcher-Vektor geht hier nicht
            .setOngoing(true)
            .addAction(sleepAction)
            .addAction(floorAction)
            .addAction(stopAction)
            .build()
        startForeground(NOTIFICATION_ID, notification)
        // M2: Overlay anlegen. Ab M3 waechst hier die volle Zustandsmaschine hin.
        if (overlay == null && android.provider.Settings.canDrawOverlays(this)) {
            overlay = MieziOverlay(this).also { it.show() }
        }
        return START_STICKY
    }

    override fun onDestroy() {
        overlay?.hide()
        overlay = null
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        const val ACTION_STOP = "eu.pikasso.miezi.STOP"
        const val ACTION_SLEEP = "eu.pikasso.miezi.SLEEP"
        const val ACTION_FLOOR = "eu.pikasso.miezi.FLOOR"
        private const val CHANNEL_ID = "miezi"
        private const val NOTIFICATION_ID = 1
    }
}
