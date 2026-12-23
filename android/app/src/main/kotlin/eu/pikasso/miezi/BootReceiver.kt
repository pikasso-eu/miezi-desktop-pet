package eu.pikasso.miezi

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent

/**
 * Autostart-Punkt analog zum XDG-Autostart/der Registry der Desktop-Versionen.
 * Noch absichtlich leer: gestartet wird erst, wenn (a) der Nutzer den Menuepunkt
 * Autostart gesetzt hat und (b) die Overlay-Berechtigung besteht – beides kommt
 * mit dem Einstellungsdatensatz in M5. Ein Start ohne startForeground() dentro
 * waerfe ausserdem einen ForegroundServiceDidNotStartInTimeException.
 */
class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Intent.ACTION_BOOT_COMPLETED) return
        // M5: if (settings.autostart && canDrawOverlays) context.startForegroundService(...)
    }
}
