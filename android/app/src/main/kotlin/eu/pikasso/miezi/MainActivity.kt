package eu.pikasso.miezi

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.view.Gravity
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView

/**
 * Fensterliche Startseite: Knopf an – Katze aus. Ab M5 wird hier das vollstaendige
 * Onboarding daraus (Overlay-Recht erklaren, Benachrichtigung, Akku-Ausnahme –
 * Vorbild: ANeko Reborn) plus die Einstellungen (Figur, Farbe, Groesse, Etage).
 */
class MainActivity : Activity() {

    private lateinit var button: Button
    private var running = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (Build.VERSION.SDK_INT >= 33) {
            requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 1)
        }
        val pad = (24 * resources.displayMetrics.density).toInt()
        setContentView(
            LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                setPadding(pad, pad * 2, pad, pad)
                gravity = Gravity.CENTER_HORIZONTAL
                addView(TextView(context).apply {
                    text = getString(R.string.main_placeholder)
                    textSize = 18f
                })
                button = Button(context).apply {
                    text = "Katze starten"
                    textSize = 18f
                    setOnClickListener { toggle() }
                }
                addView(button)
            }
        )
    }

    private fun toggle() {
        if (!Settings.canDrawOverlays(this)) {
            // Ein Erklaerungstext vor dem Sprung in die Systemeinstellung kommt in M5.
            startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                                   Uri.parse("package:$packageName")))
            return
        }
        val intent = Intent(this, MieziService::class.java)
        if (running) {
            intent.action = MieziService.ACTION_STOP
        }
        startForegroundService(intent)
        running = !running
        button.text = if (running) "Katze stoppen" else "Katze starten"
    }
}
