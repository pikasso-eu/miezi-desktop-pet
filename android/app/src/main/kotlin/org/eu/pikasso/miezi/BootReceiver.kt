package org.eu.pikasso.miezi

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent

/**
 * Autostart-Punkt analog zum XDG-Autostart/der Registry der Desktop-Versionen:
 * schlaegt nur zu, wenn (a) der Nutzer den Schalter auf der Einstellungen-Seite
 * gesetzt hat und (b) die Overlay-Berechtigung besteht. Der Dienst ruft
 * sofort startForeground() auf – ohne ihn wuerfe der Start eine
 * ForegroundServiceDidNotStartInTimeException.
 */
class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Intent.ACTION_BOOT_COMPLETED) return
        if (Prefs.autostart(context) && android.provider.Settings.canDrawOverlays(context)) {
            context.startForegroundService(Intent(context, MieziService::class.java))
        }
    }
}
