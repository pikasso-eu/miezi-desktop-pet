package org.eu.pikasso.miezi

import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.PowerManager
import android.provider.Settings
import android.view.Gravity
import android.view.View
import android.view.WindowInsets
import android.widget.HorizontalScrollView
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import org.json.JSONObject

/**
 * Fensterliche Startseite (M5): Onboarding in vier Schritten – Willkommen,
 * Overlay-Recht, Gesten, Los (Plan Kapitel 7; Akku und Benachrichtigung sind optional
 * und wohnen im „Damit Miezi zuverlaessig laeuft"-Abschnitt des Hauptbilds).
 * Alles programmatisch und im Framework-Theme gebaut, im selben warmen Design
 * wie das Kater-Menue (MieziUi). fillViewport + Gewichte strecken jede Seite
 * auf die volle Hoehe, damit es auf grossen wie kleinen Handys getragen wirkt.
 */
class MainActivity : Activity() {

    private lateinit var page: LinearLayout
    private var step = -1                       // -1 = Hauptbildschirm, -2 = Einstellungen, 0..3 = Onboarding

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val scroller = ScrollView(this).apply {
            setBackgroundColor(MieziUi.PAPER)
            isFillViewport = true               // Seite strecken, wenn Inhalt Kuerze hat
        }
        page = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            val p = MieziUi.dp(this@MainActivity, 30f)
            // Nur der Design-Abstand – die Balken des Geraets kommen oben als Insets dazu.
            setPadding(p, MieziUi.dp(this@MainActivity, 18f), p, MieziUi.dp(this@MainActivity, 12f))
        }
        scroller.addView(page, LinearLayout.LayoutParams(-1, -1))
        setContentView(scroller)
        // Die Balken des Geraets stehen ueber dem Papierton – ohne diesen Zuruf malt
        // Android Uhr, Netz und die Katze der Statusleiste weiss auf cremefarbenem Grund,
        // und nichts davon ist zu lesen (auf dem Emulator gesehen: weisse Uhr auf #fbf6ec).
        // Ab API 30 regelt das der InsetsController, darunter die alten SystemUi-Flaggen.
        if (android.os.Build.VERSION.SDK_INT >= 30) {
            val light = android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS or
                        android.view.WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS
            window.insetsController?.setSystemBarsAppearance(light, light)
        } else {
            @Suppress("DEPRECATION")
            window.decorView.systemUiVisibility =
                android.view.View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or
                android.view.View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR
        }
        // Ab Android 15 zeichnet jede App bis unter Status- und Navigationsleiste.
        // Feste 40/32-dp-Aende reichten dort nicht: bei Drei-Tasten-Navigation und
        // grosser Schrift lag Inhalt unter der Leiste (B.3-8).
        scroller.setOnApplyWindowInsetsListener { v, insets ->
            val bars = barsOf(insets)
            v.setPadding(bars[0], bars[1], bars[2], bars[3])
            insets
        }
        step = when (intent?.getStringExtra("page")) {
            "settings" -> -2                    // adb-Direktweg fuer Screenshots und Tests
            "picker" -> -3
            else -> if (Prefs.onboarded(this)) -1 else 0
        }
        // Zurueck-Navigation: ab Android 16 (targetSdk 36) ruft das System onBackPressed()
        // nicht mehr auf – Predictive Back ist Pflicht. Darum zusaetzlich der neue
        // Dispatcher; die alte Ueberschreibung bleibt fuer Android 9–12 (A.3-1).
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            try {
                onBackInvokedDispatcher.registerOnBackInvokedCallback(
                    android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT) { back() }
            } catch (e: Exception) {
                MieziLog.warn("back dispatcher", e)
            }
        }
        Prefs.migrateColourPerAnimal(this)
        render()
    }

    /** Die System-Bar-Insets als [links, oben, rechts, unten] – auf API 28 wie auf 36. */
    @Suppress("DEPRECATION")
    private fun barsOf(insets: WindowInsets): IntArray =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            val b = insets.getInsets(WindowInsets.Type.systemBars())
            intArrayOf(b.left, b.top, b.right, b.bottom)
        } else {
            intArrayOf(insets.systemWindowInsetLeft, insets.systemWindowInsetTop,
                       insets.systemWindowInsetRight, insets.systemWindowInsetBottom)
        }

    // Laeuft die App schon, bringt ein Start aus dem Katzenmenue nur die Aufgabe
    // nach vorn – das page-Extra kaeme in onCreate nie an. Also hier anwenden;
    // das folgende onResume rendert die neue Seite von selbst.
    override fun onNewIntent(intent: android.content.Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        when (intent.getStringExtra("page")) {
            "settings" -> { step = -2; render() }
            "picker" -> { step = -3; render() }
        }
    }

    override fun onResume() {
        super.onResume()
        // Ob die Katze laeuft, fragt die App jetzt den Dienst im selben Prozess –
        // kein Herzschlag mehr, der jede Sekunde eine Datei beschreibt (A.3-3).
        render()
    }

    /** Eine Ebene zurueck. Dieselbe Sprungliste fuer Systemtaste, Geste und den Pfeil „←".
     *  Auf der Startseite heisst „zurueck": App in den Hintergrund, Miezi bleibt auf dem
     *  Schirm und laeuft weiter. */
    private fun back() {
        when {
            step > 0 -> { step--; render() }
            step == -2 -> { step = -1; render() }
            step == -3 -> { step = -2; render() }
            step == -1 -> moveTaskToBack(true)
            else -> finish()
        }
    }

    @Suppress("DEPRECATION", "OVERRIDE_DEPRECATION")   // Android 9–12 rufen noch onBackPressed,
    override fun onBackPressed() {                              // ab Android 16 nur der Dispatcher
        back()
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, results: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, results)
        render()
    }

    // ---------------------------------------------------------------- Baegeruest
    private fun dp(v: Number) = MieziUi.dp(this, v.toFloat())

    private fun render() {
        page.removeAllViews()
        when (step) {
            0 -> welcome()
            1 -> stepOverlay()
            2 -> stepGestures()
            3 -> stepGo()
            -2 -> settings()
            -3 -> colorPicker()
            else -> home()
        }
    }

    /** Gewichts-Strecke: verteilt die Inhalte ueber die volle Bildschirmhoehe. */
    private fun spacer(weight: Float = 1f) {
        page.addView(View(this).apply {
            layoutParams = LinearLayout.LayoutParams(0, 0, weight)
        })
    }

    /** Fortschritts-Punkte (fuelft sich bis zum aktuellen Schritt) + Titel + Text. */
    private fun head(active: Int, title: String, body: String) {
        val dots = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER }
        for (i in 0..3) dots.addView(View(this).apply {
            background = MieziUi.rounded(this@MainActivity, 5f,
                                          if (i <= active) MieziUi.ACCENT else MieziUi.DIVIDER)
            layoutParams = LinearLayout.LayoutParams(dp(10), dp(10)).apply { marginEnd = dp(9) }
        })
        page.addView(dots)
        page.addView(MieziUi.title(this, title))
        page.addView(MieziUi.body(this, body))
    }

    private fun hero(sprite: String, scale: Int, topDp: Int = 0) {
        // Das Startbild zeigt die gewaehlte Figur – und ihre eigene Fellfarbe.
        val ch = Prefs.character(this)
        val sc = if (ch == "orange") scale - 2 else scale   // Orangen-Grid ist groesser
        page.addView(ImageView(this).apply {
            setImageBitmap(MieziUi.catHero(this@MainActivity, sprite, sc,
                    charId = ch, color = Prefs.color(this@MainActivity, ch).ifEmpty { null }))
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(topDp); gravity = Gravity.CENTER_HORIZONTAL }
        })
    }

    private fun primary(label: String, onClick: () -> Unit) {
        val b = MieziUi.button(this, label, onClick)
        b.layoutParams = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { topMargin = dp(20); gravity = Gravity.CENTER_HORIZONTAL }
        page.addView(b)
    }

    private fun flat(label: String, onClick: () -> Unit) {
        val b = MieziUi.flatButton(this, label, onClick)
        b.layoutParams = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { topMargin = dp(8); gravity = Gravity.CENTER_HORIZONTAL }
        page.addView(b)
    }

    private fun statusPill(ok: Boolean) {
        val p = MieziUi.pill(this, ok, getString(R.string.perm_granted), getString(R.string.perm_missing))
        p.layoutParams = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { topMargin = dp(22); gravity = Gravity.CENTER_HORIZONTAL }
        page.addView(p)
    }

    // ---------------------------------------------------------------- Onboarding
    private fun welcome() {
        head(0, getString(R.string.app_name), getString(R.string.onb_welcome_body))
        spacer(1f)
        hero("sit1", 9)
        primary(getString(R.string.onb_start)) { step = 1; render() }
        spacer(1.4f)
    }

    /** Schritt 1: "Ohne sie liegt Miezi nicht ueber deinen Apps, sondern gar nicht."
     *  Ist das Recht schon gewaehrt, ist Weiter der Primaerknopf – der Sprung in die
     *  Systemeinstellung waere dann nur noch Ruickschritt. */
    private fun stepOverlay() {
        head(1, getString(R.string.onb_overlay_title), getString(R.string.onb_overlay_body))
        val granted = Settings.canDrawOverlays(this)
        statusPill(granted)
        if (granted) {
            primary(getString(R.string.onb_next)) { step = 2; render() }
            flat(getString(R.string.onb_open_settings)) { openOverlaySettings() }
        } else {
            primary(getString(R.string.onb_open_settings)) { openOverlaySettings() }
            flat(getString(R.string.onb_next)) { step = 2; render() }
        }
        spacer(1.2f)
        hero("walk1", 8)
        spacer(0.6f)
    }

    /** Schritt 2: die Gesten-Karte. Ohne sie findet höchstens jemand das Streicheln (B.2-1). */
    private fun stepGestures() {
        head(2, getString(R.string.onb_gestures_title), getString(R.string.onb_gestures_body))
        spacer(1f)
        hero("sit1", 8)
        primary(getString(R.string.onb_next)) { step = 3; render() }
        spacer(0.8f)
    }

    /** Schritt 3: Los – Katze hüpft auf ihre Etage. Akku/Meldungen warten im Hauptbild. */
    private fun stepGo() {
        head(3, getString(R.string.onb_go_title), getString(R.string.onb_go_body))
        spacer(1f)
        hero("jump1", 9)
        primary(getString(R.string.main_start, charLabel(Prefs.character(this)))) {
            Prefs.setOnboarded(this, true)
            step = -1
            if (!MieziService.alive) toggleCat() else render()
        }
        spacer(1.4f)
    }

    // ---------------------------------------------------------------- Hauptbildschirm
    private fun home() {
        // Pfeil links oben: "zurueck" heisst auf der Startseite die App in den
        // Hintergrund schicken – die Katze bleibt auf dem Schirm und laeuft weiter.
        val top = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        top.addView(TextView(this).apply {
            text = "\u2190"
            contentDescription = getString(R.string.back)
            textSize = 26f
            setTextColor(MieziUi.MUTED)
            setPadding(dp(4), dp(12), dp(16), dp(12))
            MieziUi.ripple(this)
            isClickable = true
            setOnClickListener { moveTaskToBack(true) }
        })
        page.addView(top)
        hero("sit1", 6, 2)
        val isRunning = MieziService.alive
        val who = charLabel(Prefs.character(this))
        page.addView(TextView(this).apply {
            text = getString(if (isRunning) R.string.home_running else R.string.home_idle, who)
            textSize = 17f
            setTextColor(MieziUi.INK)
            gravity = Gravity.CENTER
            setPadding(0, dp(10), 0, 0)
        })
        // Laeuft die Katze, sind die Einstellungen die Hauptaktion – der Stop
        // soll nicht lauter sein als noetig.
        if (isRunning) {
            primary(getString(R.string.set_title)) { step = -2; render() }
            flat(getString(R.string.main_stop, who)) { toggleCat() }
        } else {
            primary(getString(R.string.main_start, who)) { toggleCat() }
            flat(getString(R.string.set_title)) { step = -2; render() }
        }
        // „Kurz verstecken" aus dem Katzenmenue: hier ist der einzige Ort, sie
        // vorzeitig zurueckzuholen (an der Katze kommt man ja nicht mehr dran).
        val hidden = MieziService.alive && Prefs.hideUntil(this) > System.currentTimeMillis()
        if (hidden) flat(getString(R.string.menu_show)) {
            startForegroundService(Intent(this, MieziService::class.java)
                                       .setAction(MieziService.ACTION_SHOW))
            render()
        }

        page.addView(View(this).apply {
            setBackgroundColor(MieziUi.DIVIDER)
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, 1
            ).apply { topMargin = dp(16); bottomMargin = dp(4) }
        })
        page.addView(TextView(this).apply {
            text = getString(R.string.home_extras_title)
            textSize = 14f
            setTextColor(MieziUi.MUTED)
            setPadding(dp(4), dp(8), 0, 0)
        })
        permRow("\uD83D\uDC41", getString(R.string.home_overlay), Settings.canDrawOverlays(this),
                optional = false) { openOverlaySettings() }
        section(getString(R.string.home_problems))
        permRow("\uD83D\uDD0B", getString(R.string.home_battery), ignoringBatteryOptimization(),
                optional = true) { batteryDialog() }
        permRow("\uD83D\uDD14", getString(R.string.home_notify),
                notificationsAllowed(), optional = true) {
            // Sprung oder Anfrage? Die Frage steht an der Permission, nicht am Schalter:
            // wer die Meldung in den Einstellungen abdreht, hat die Erlaubnis noch –
            // requestPermissions verpufft dann still und der Tipp geht ins Leere. Also:
            // Permission erteilt (oder vor API 33) -> geradeaus in die Meldungs-Einstellungen,
            // dort laesst sich an- wie abschalten (direkt setzen verbietet Google).
            val granted = Build.VERSION.SDK_INT < 33 ||
                    checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) ==
                            PackageManager.PERMISSION_GRANTED
            if (granted) openNotificationSettings()
            else requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), REQ_NOTIF)
        }
        // Fusszeile: Einfuehrung · Rechtliches · Info – die Android-Pflicht-Links
        // (Datenschutz) und die Referenzen, dezent auf einer Zeile.
        page.addView(LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
            setPadding(0, dp(12), 0, 0)
            addView(footLink(getString(R.string.home_replay)) { step = 0; render() })
            addView(footDot())
            addView(footLink(getString(R.string.home_legal)) { legalDialog() })
            addView(footDot())
            addView(footLink(getString(R.string.home_info)) { infoDialog() })
        })
        spacer(1f)
    }

    private fun footLink(label: String, color: Int = MieziUi.MUTED, onClick: () -> Unit) = TextView(this).apply {
        text = label
        textSize = 15f
        setTextColor(color)
        setPadding(dp(12), dp(8), dp(12), dp(8))
        MieziUi.ripple(this)
        isClickable = true
        setOnClickListener { onClick() }
    }

    private fun footDot() = TextView(this).apply {
        text = "·"
        textSize = 15f
        setTextColor(MieziUi.DIVIDER)
        setPadding(0, dp(10), 0, dp(10))
    }

    // ---------------------------------------------------------------- Rechtliches & Info
    /** Datenschutzerklaerung als Dialog – die App hat keinen Internetzugriff, das
     *  ist der Kern der Aussage; Volltext liegt anklickbar auf der Website. */
    private fun legalDialog() {
        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(24), dp(14), dp(24), 0)
        }
        content.addView(TextView(this).apply {
            text = getString(R.string.legal_body)
            textSize = 15f
            setTextColor(MieziUi.INK)
            setLineSpacing(0f, 1.15f)
        })
        content.addView(footLink(getString(R.string.info_website), MieziUi.ACCENT) {
            openUrl(getString(R.string.info_website_url))
        })
        android.app.AlertDialog.Builder(this)
            .setTitle(R.string.legal_title)
            .setView(content)
            .setPositiveButton(android.R.string.ok, null)
            .show()
    }

    /** Info-Dialog: Version, Website und GitHub – Links oeffnen den Browser.
     *  Dazu der Fehlerbericht: die letzten internen Meldungen wandern in die
     *  Zwischenablage und von dort in die Support-Mail (A.3-4). */
    private fun infoDialog() {
        val version = try {
            packageManager.getPackageInfo(packageName, 0).versionName
        } catch (e: Exception) {
            MieziLog.warn("versionName", e)
            ""
        }
        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(24), dp(14), dp(24), 0)
        }
        content.addView(TextView(this).apply {
            text = getString(R.string.info_body, version)
            textSize = 15f
            setTextColor(MieziUi.INK)
            setLineSpacing(0f, 1.15f)
        })
        content.addView(footLink(getString(R.string.info_website), MieziUi.ACCENT) { openUrl(getString(R.string.info_website_url)) })
        content.addView(footLink(getString(R.string.info_github), MieziUi.ACCENT) { openUrl(getString(R.string.info_github_url)) })
        content.addView(footLink(getString(R.string.info_email), MieziUi.ACCENT) { openUrl(getString(R.string.info_email_url)) })
        if (!MieziLog.isEmpty())
            content.addView(footLink(getString(R.string.info_log), MieziUi.ACCENT) { copyLog() })
        android.app.AlertDialog.Builder(this)
            .setTitle(R.string.app_name)
            .setView(content)
            .setPositiveButton(android.R.string.ok, null)
            .show()
    }

    private fun copyLog() {
        try {
            val cm = getSystemService(CLIPBOARD_SERVICE) as android.content.ClipboardManager
            cm.setPrimaryClip(android.content.ClipData.newPlainText("Miezi", MieziLog.report()))
            Toast.makeText(this, R.string.info_log_copied, Toast.LENGTH_LONG).show()
        } catch (e: Exception) {
            MieziLog.warn("copyLog", e)
        }
    }

    private fun openUrl(url: String) {
        try {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
        } catch (e: Exception) {
            // Kein Browser auf dem Geraet – dann eben still, aber im Protokoll.
            MieziLog.warn("openUrl", e)
        }
    }

    /** Titel mit zurueckzeigendem Pfeil links daneben (derselbe Sprung wie die Systemtaste). */
    private fun headerRow(titleText: String, onBack: () -> Unit) {
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        row.addView(TextView(this).apply {
            text = "\u2190"
            contentDescription = getString(R.string.back)
            textSize = 26f
            setTextColor(MieziUi.MUTED)
            setPadding(dp(4), dp(12), dp(16), dp(12))
            MieziUi.ripple(this)
            isClickable = true
            setOnClickListener { onBack() }
        })
        row.addView(MieziUi.title(this, titleText).apply {
            layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
        })
        page.addView(row)
    }

    // ---------------------------------------------------------------- Einstellungen
    /** Figur, Farbe, Groesse, Etage, Oben-Stil, Autostart – alles sofort in die
     *  Prefs und per ACTION_SETTINGS zur laufenden Katze (Plan M5). */
    private fun settings() {
        headerRow(getString(R.string.set_title)) { step = -1; render() }

        section(getString(R.string.set_character))
        val figs = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER }
        for ((n, id) in characterIds().withIndex()) {
            val sel = Prefs.character(this) == id
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER
                background = MieziUi.rounded(this@MainActivity, 18f,
                                             if (sel) 0x22C9913F else MieziUi.CARD, 1,
                                             if (sel) MieziUi.ACCENT else MieziUi.DIVIDER)
                setPadding(dp(10), dp(12), dp(10), dp(8))
                MieziUi.ripple(this)
                isClickable = true
                layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
                    .apply { marginStart = if (n == 0) 0 else dp(8) }
                setOnClickListener { Prefs.setCharacter(this@MainActivity, id); applyNow(); render() }
            }
            // Feste Bildhoehe: die Orange Katze ist ein kleineres Sprite und würde
            // ihre Karte sonst einen Daumenbreit kuerzer machen – alle drei Kaerten
            // sollen gleiche Quadratgroesse haben.
            card.addView(ImageView(this).apply {
                // Jedes Tier zeigt sich in seiner *eigenen* Farbe – so sieht man auf einen
                // Blick, wer gerade welches Fell traegt, ohne umschalten zu muessen.
                setImageBitmap(MieziUi.catHero(this@MainActivity, "sit1",
                                             if (id == "orange") 4 else 3,
                                             charId = id,
                                             color = Prefs.color(this@MainActivity, id).ifEmpty { null }))
                scaleType = ImageView.ScaleType.FIT_CENTER
                contentDescription = charLabel(id)
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.WRAP_CONTENT, dp(58)
                ).apply { gravity = Gravity.CENTER }
            })
            card.addView(TextView(this).apply {
                text = charLabel(id)
                textSize = 12f
                setTextColor(MieziUi.INK)
                gravity = Gravity.CENTER
                setPadding(0, dp(6), 0, 0)
            })
            // TalkBack soll hoeren, welche Figur gewaehlt ist (B.3-5).
            card.isSelected = sel
            figs.addView(card)
        }
        page.addView(figs)

        section("${getString(R.string.set_color)} · ${charLabel(Prefs.character(this))}")
        val colorScroll = HorizontalScrollView(this).apply {
            isHorizontalScrollBarEnabled = false
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
            )
        }
        val colorRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER }
        for ((label, hex) in colorMenu()) {
            val now = Prefs.color(this) == (hex ?: "")
            val item = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER
                setPadding(dp(6), dp(6), dp(6), dp(4))
                MieziUi.ripple(this)
                isClickable = true
                contentDescription = label
                isSelected = now
                setOnClickListener { Prefs.setColor(this@MainActivity, hex ?: ""); applyNow(); render() }
            }
            item.addView(View(this).apply {
                background = MieziUi.rounded(this@MainActivity, 24f,
                                             hex?.let { android.graphics.Color.parseColor(it) }
                                                 ?: MieziUi.CREAM, if (now) 3 else 1,
                                             if (now) MieziUi.ACCENT else MieziUi.DIVIDER)
                layoutParams = LinearLayout.LayoutParams(dp(46), dp(46))
            })
            item.addView(TextView(this).apply {
                text = label
                textSize = 12f
                gravity = Gravity.CENTER
                setTextColor(if (now) MieziUi.ACCENT else MieziUi.MUTED)
                setPadding(0, dp(6), 0, 0)
                // Name zentriert unter dem Teller, in der Spaltenbreite –
                // sonst steht "Blaugrau" links und verliert sein u am Rand.
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT)
            })
            colorRow.addView(item, LinearLayout.LayoutParams(dp(64), LinearLayout.LayoutParams.WRAP_CONTENT))
        }
        // "Eigene Farbe …" wie auf dem Desktop: freier Ton ueber drei Regler.
        // Traegt Miezi einen eigenen Ton, traegt dieser Teller ihn auch – als aktiver Punkt.
        val own = Prefs.color(this)
        val ownActive = own.isNotEmpty() && colorMenu().none { (it.second ?: "") == own }
        val ownColor = if (ownActive) android.graphics.Color.parseColor(own) else MieziUi.CREAM
        val custom = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(6), dp(6), dp(6), dp(4))
            MieziUi.ripple(this)
            isClickable = true
            contentDescription = getString(R.string.color_custom)
            isSelected = ownActive
            setOnClickListener { step = -3; render() }
        }
        custom.addView(View(this).apply {
            background = if (ownActive)
                MieziUi.rounded(this@MainActivity, 23f, ownColor, 3, MieziUi.ACCENT)
            else MieziUi.rainbow(this@MainActivity)
            layoutParams = LinearLayout.LayoutParams(dp(46), dp(46))
        })
        custom.addView(TextView(this).apply {
            text = getString(R.string.color_custom)
            textSize = 12f
            gravity = Gravity.CENTER
            setTextColor(if (ownActive) MieziUi.ACCENT else MieziUi.MUTED)
            setPadding(0, dp(6), 0, 0)
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT)
        })
        colorRow.addView(custom, LinearLayout.LayoutParams(dp(64), LinearLayout.LayoutParams.WRAP_CONTENT))
        colorScroll.addView(colorRow)
        page.addView(colorScroll)
        // Traegt Miezi einen eigenen Ton, soll man ihn sehen – Reihe von selbst
        // zum aktiven Teller rollen lassen, statt ihn rechts hinter der Kante zu verstecken.
        if (ownActive) colorScroll.post { colorScroll.smoothScrollTo(colorRow.width, 0) }

        section(getString(R.string.set_size))
        chipRow(listOf("klein" to getString(R.string.size_small),
                       "mittel" to getString(R.string.size_mid),
                       "gross" to getString(R.string.size_big)).map { (id, label) ->
            Triple(label, Prefs.size(this) == id,
                   { Prefs.setSize(this, id); applyNow(); render() } as () -> Unit)
        })

        section(getString(R.string.set_floor))
        chipRow(listOf("bottom", "top").map {
            Triple(getString(if (it == "top") R.string.floor_top else R.string.floor_bottom),
                   Prefs.floor(this) == it,
                   { Prefs.setFloor(this, it); applyNow(); render() } as () -> Unit)
        })

        section(getString(R.string.set_topstyle))
        chipRow(listOf("upright", "hang").map {
            Triple(getString(if (it == "hang") R.string.topstyle_hang else R.string.topstyle_upright),
                   Prefs.topStyle(this) == it,
                   { Prefs.setTopStyle(this, it); applyNow(); render() } as () -> Unit)
        })

        // Gesten-Karte auch hier: wer die Einfuehrung ueberschlagen hat, findet die
        // Handgriffe trotzdem noch (B.3-1).
        section(getString(R.string.set_gestures))
        page.addView(TextView(this).apply {
            text = getString(R.string.onb_gestures_body)
            textSize = 15f
            setTextColor(MieziUi.INK)
            setLineSpacing(dp(4).toFloat(), 1f)
            background = MieziUi.rounded(this@MainActivity, 14f, MieziUi.CARD, 1)
            setPadding(dp(18), dp(14), dp(18), dp(14))
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT)
        })

        // Autostart und Vollbild-Rückzug: die beiden Schalter der Seite.
        fun switchRow(label: String, checked: Boolean, onChange: (Boolean) -> Unit) {
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                background = MieziUi.rounded(this@MainActivity, 16f, MieziUi.CARD, 1)
                setPadding(dp(18), dp(10), dp(12), dp(10))
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply { topMargin = dp(20) }
            }
            row.addView(TextView(this).apply {
                text = label
                textSize = 16f
                setTextColor(MieziUi.INK)
                layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
            })
            row.addView(android.widget.Switch(this).apply {
                isChecked = checked
                setOnCheckedChangeListener { _, on -> onChange(on) }
            })
            page.addView(row)
        }
        // Autostart – analog zum Desktop-Menuepunkt.
        switchRow(getString(R.string.set_autostart), Prefs.autostart(this)) {
            Prefs.setAutostart(this, it)
        }
        // Der Vollbild-Rückzug kommt standardmäßig nicht: randlos zeichnet heute
        // fast alles, und „die Katze ist einfach weg" irritiert mehr, als es hilft.
        switchRow(getString(R.string.set_fullscreen), Prefs.fullscreenHide(this)) {
            Prefs.setFullscreenHide(this, it)
            applyNow()                              // die laufende Katze bewertet es sofort neu
        }
        page.addView(TextView(this).apply {
            text = getString(R.string.set_fullscreen_hint)
            textSize = 13f
            setTextColor(MieziUi.MUTED)
            setPadding(dp(6), dp(6), 0, 0)
        })

        // Gamification: die Katza zaehlt ihr Leben mit (Overlay fluenscht in die Prefs).
        // Ueberschrift traegt den Geburtstag – "Miezis Leben seit 24.12.2026".
        val since = Prefs.statsSince(this).let {
            if (it == 0L) {
                Prefs.setStatsSince(this, System.currentTimeMillis())
                System.currentTimeMillis()
            } else it
        }
        section(getString(R.string.stats_title,
                java.text.DateFormat.getDateInstance(java.text.DateFormat.MEDIUM)
                      .format(java.util.Date(since))))   // de: 24.12.2026, en: 24 Dec 2026
        val meters = Prefs.distPx(this) / resources.displayMetrics.density / 100f
        statRow("\uD83D\uDEB6", getString(R.string.stat_walked, fmtMeters(meters)))
        statRow("\u270B", getString(R.string.stat_dragged, Prefs.drags(this)))
        statRow("\uD83D\uDC97", getString(R.string.stat_petted, Prefs.pets(this)))
        statRow("\uD83D\uDE34", getString(R.string.stat_slept,
                                           String.format(java.util.Locale.getDefault(), "%.1f",
                                            Prefs.sleepTicks(this) * 0.05 / 3600.0)))
        // Zuruecksetzen loescht Miezis ganzes Leben – eine Rueckfrage vorher ist billig (B.3-10).
        flat(getString(R.string.stats_reset)) {
            android.app.AlertDialog.Builder(this)
                .setTitle(R.string.stats_reset_title)
                .setMessage(R.string.stats_reset_body)
                .setNegativeButton(android.R.string.cancel, null)
                .setPositiveButton(R.string.stats_reset_yes) { _, _ -> resetStats() }
                .show()
        }
        spacer(1f)
    }

    private fun resetStats() {
        Prefs.resetStats(this)
        // Die laufende Katze traegt die Zaehler im Speicher und fluenscht alle 5 s –
        // ohne Hinweis wuerden ihre alten Werte die Zuruecksetzung ueberschreiben.
        if (MieziService.alive) {
            startForegroundService(Intent(this, MieziService::class.java)
                                       .setAction(MieziService.ACTION_STATS))
        }
        render()
    }

    private fun statRow(icon: String, text: String) {
        page.addView(TextView(this).apply {
            this.text = getString(R.string.stat_row_fmt, icon, text)
            textSize = 15f
            setTextColor(MieziUi.INK)
            background = MieziUi.rounded(this@MainActivity, 14f, MieziUi.CARD, 1)
            setPadding(dp(18), dp(12), dp(18), dp(12))
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(8) }
        })
    }

    private fun fmtMeters(m: Float): String =
        if (m < 10f) String.format(java.util.Locale.getDefault(), "%.1f", m) else m.toInt().toString()

    // ---------------------------------------------------------------- Farb-Mischer
    private val hsv = FloatArray(3)

    /** "Eigene Farbe …" wie auf dem Desktop: HSV-Regler, live die Katze selbst, Uebernehmen.
     *  Vorher zeigte ein farbiger Kreis, was die Katze bekommen soll – jetzt sitzt sie
     *  selbst da und changing den Ton mit (B.3-10). */
    private fun colorPicker() {
        headerRow(getString(R.string.set_color)) { step = -2; render() }
        android.graphics.Color.colorToHSV(
            android.graphics.Color.parseColor(Prefs.color(this).ifEmpty { "#e6d2a6" }), hsv)
        val preview = ImageView(this).apply {
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(18); gravity = Gravity.CENTER_HORIZONTAL }
        }
        var painted = ""
        fun paint() {
            val hex = String.format(java.util.Locale.US, "#%06x",
                      0xFFFFFF and android.graphics.Color.HSVToColor(hsv))
            if (hex == painted) return                  // nicht jeden Reglerstrich, nur jede echte Aenderung
            painted = hex
            preview.setImageBitmap(MieziUi.catHero(this@MainActivity, "sit1", 7,
                    charId = Prefs.character(this@MainActivity), color = hex))
        }
        paint()
        page.addView(preview)
        sliderRow(getString(R.string.picker_hue), 360, hsv[0]) { hsv[0] = it; paint() }
        sliderRow(getString(R.string.picker_sat), 100, hsv[1] * 100) { hsv[1] = it / 100f; paint() }
        sliderRow(getString(R.string.picker_val), 100, hsv[2] * 100) { hsv[2] = it / 100f; paint() }
        primary(getString(R.string.picker_apply)) {
            Prefs.setColor(this, String.format(java.util.Locale.US, "#%06x",
                    0xFFFFFF and android.graphics.Color.HSVToColor(hsv)))
            applyNow()
            step = -2
            render()
        }
        spacer(1f)
    }

    private fun sliderRow(label: String, max: Int, init: Float, onChange: (Float) -> Unit) {
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(16) }
        }
        box.addView(TextView(this).apply {
            text = label
            textSize = 14f
            setTextColor(MieziUi.MUTED)
        })
        box.addView(android.widget.SeekBar(this).apply {
            this.max = max
            progress = init.toInt().coerceIn(0, max)
            setOnSeekBarChangeListener(object : android.widget.SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(sb: android.widget.SeekBar?, p: Int, fromUser: Boolean) =
                    onChange(p.toFloat())
                override fun onStartTrackingTouch(sb: android.widget.SeekBar?) {}
                override fun onStopTrackingTouch(sb: android.widget.SeekBar?) {}
            })
        })
        page.addView(box)
    }

    private fun section(text: String) {
        page.addView(TextView(this).apply {
            this.text = text
            textSize = 14f
            setTextColor(MieziUi.MUTED)
            setPadding(dp(4), dp(14), 0, dp(4))
        })
    }

    /** Eine Zeile Pillen; die aktive ist bernsteinfarben gefuellt. */
    private fun chipRow(items: List<Triple<String, Boolean, () -> Unit>>) {
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER }
        for ((i, it) in items.withIndex()) {
            val (label, sel, onClick) = it
            val b = TextView(this).apply {
                text = label
                textSize = 15f
                setTextColor(if (sel) 0xFFFFFFFF.toInt() else MieziUi.INK)
                gravity = Gravity.CENTER
                background = MieziUi.rounded(this@MainActivity, 22f,
                                             if (sel) MieziUi.ACCENT else MieziUi.CARD, 1)
                setPadding(dp(20), dp(10), dp(20), dp(10))
                MieziUi.ripple(this)
                isClickable = true
                isSelected = sel            // TalkBack meldet die aktive Pille als ausgewählt
                layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
                    .apply { marginStart = if (i == 0) 0 else dp(8) }
                setOnClickListener { onClick() }
            }
            row.addView(b)
        }
        page.addView(row)
    }

    /** Einstellungen sind in den Prefs – die laufende Katze soll sie sofort holen. */
    private fun applyNow() {
        if (MieziService.alive) {
            startForegroundService(Intent(this, MieziService::class.java)
                                       .setAction(MieziService.ACTION_SETTINGS))
        }
    }

    // Figurenname jetzt in MieziUi.charName (braucht auch der Frontdienst);
    // die Fellnamen bleiben hier App-Stoff mit JSON-Rueckfall.
    private val colorNameRes = mapOf(
        "Original" to R.string.color_original,
        "Grau" to R.string.color_grau,
        "Rot" to R.string.color_rot,
        "Creme" to R.string.color_creme,
        "Weiss" to R.string.color_weiss,
        "Blaugrau" to R.string.color_blaugrau,
        "Braun" to R.string.color_braun)

    private fun charLabel(id: String): String = MieziUi.charName(this, id)

    private var characterIdsCache: List<String>? = null
    /** Welche Figuren im APK liegen, steht im Manifest – das schreibt der Sprite-Export.
     *  Ein neues Tier braucht dann nur seine JSON-Datei, nicht noch eine Liste im Code. */
    private fun characterIds(): List<String> = characterIdsCache ?: run {
        val o = JSONObject(assets.open("sprites/manifest.json").bufferedReader().use { it.readText() })
        val arr = o.getJSONArray("characters")
        (0 until arr.length()).map { arr.getString(it) }.also { characterIdsCache = it }
    }

    private var colorMenuCache: List<Pair<String, String?>>? = null    /** Fellfarben-Menue aus dem M0-Manifest: [label, hex|null] – Label ueersetzt. */
    private fun colorMenu(): List<Pair<String, String?>> = colorMenuCache ?: run {
        val o = JSONObject(assets.open("sprites/manifest.json").bufferedReader().use { it.readText() })
        val arr = o.getJSONArray("colors")
        (0 until arr.length()).map {
            val p = arr.getJSONArray(it)
            val de = p.getString(0)
            (colorNameRes[de]?.let { r -> getString(r) } ?: de) to
                    (if (p.isNull(1)) null else p.getString(1))
        }.also { colorMenuCache = it }
    }

    /** Zeile mit Pille. `optional` = grau „Aus" statt rot „Noch nicht" (nur die
     *  Overlay-Berechtigung ist ein Muss, alles andere ist freiwillig). */
    private fun permRow(icon: String, label: String, ok: Boolean, optional: Boolean = false,
                        onClick: () -> Unit) {
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            background = MieziUi.rounded(this@MainActivity, 16f, MieziUi.CARD, 1)
            setPadding(dp(18), dp(12), dp(14), dp(12))
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(8) }
            MieziUi.ripple(this)
            isClickable = true
            setOnClickListener { onClick() }
        }
        row.addView(TextView(this).apply { text = icon; textSize = 18f })
        row.addView(TextView(this).apply {
            text = label
            textSize = 16f
            setTextColor(MieziUi.INK)
            layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
                .apply { marginStart = dp(14) }
        })
        row.addView(MieziUi.pill(this, ok, getString(R.string.perm_granted),
                                 getString(if (optional) R.string.perm_off else R.string.perm_missing),
                                 optional))
        page.addView(row)
    }

    // ---------------------------------------------------------------- Aktionen
    private fun toggleCat() {
        if (!MieziService.alive && !Settings.canDrawOverlays(this)) {
            Toast.makeText(this, R.string.toast_no_overlay, Toast.LENGTH_LONG).show()
            openOverlaySettings()
            render()                              // auch beim Abort zurueck auf den Hauptbildschirm zeichnen
            return
        }
        val intent = Intent(this, MieziService::class.java)
        if (MieziService.alive) {
            intent.action = MieziService.ACTION_STOP
            MieziService.alive = false
        } else {
            // Der Dienst setzt den Flag selbst – aber erst in seiner naechsten
            // Nachricht, und die Startseite will sofort "laeuft" zeigen.
            MieziService.alive = true
        }
        startForegroundService(intent)
        render()
    }

    private fun openOverlaySettings() {
        startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))
    }

    private fun ignoringBatteryOptimization(): Boolean =
        (getSystemService(POWER_SERVICE) as PowerManager).isIgnoringBatteryOptimizations(packageName)

    /** Steht die Meldung zu? Ab API 33 ist das POST_NOTIFICATIONS, der Manager sieht
     *  ausserdem den master-Schalter, den jemand in den Einstellungen abgestellt hat –
     *  die Pille zeigt also die Wahrheit, nicht nur die Permission-Akte. */
    private fun notificationsAllowed(): Boolean =
        (getSystemService(NOTIFICATION_SERVICE) as android.app.NotificationManager)
            .areNotificationsEnabled()

    /** Die Meldungs-Einstellungen der App: der einzige Ort, wo man sie wieder abschalten
     *  kann (direkt setzen verbietet Google, hinspringen ist erlaubt). */
    private fun openNotificationSettings() {
        try {
            startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                               .putExtra(Settings.EXTRA_APP_PACKAGE, packageName))
        } catch (e: Exception) {
            MieziLog.warn("notif settings", e)
            openAppDetails()
        }
    }

    /** Kein Direkt-Dialog mehr: `ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` braucht die
     *  gleichnamige Berechtigung, und Google laesst sie einem Desktop-Pet nicht durch
     *  (A.3-10, Play-Ablehnungsrisiko). Wie beim Rechtliches-Dialog: erklaerender Text,
     *  und das Sprung-Verb sitzt als Accent-Span mitten im Satz – wer „Akku-Optimierung
     *  öffnen" liest, tippt genau dahin, statt die Phrase unter dem Text noch einmal als
     *  Button zu sehen. „Abbrechen" steht abgesetzt als einziger Dialog-Button unten. */
    private fun batteryDialog() {
        var dialog: android.app.AlertDialog? = null
        val body = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(24), dp(6), dp(24), 0)
            fun text(res: Int, top: Int = 0) = addView(TextView(this@MainActivity).apply {
                setText(res)
                textSize = 15f
                setTextColor(MieziUi.INK)
                setLineSpacing(0f, 1.15f)
            }, LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = top })
            // Route = „• [Link-Wort] …Rest des Satzes.". Der Accent-Span traegt den
            // Sprung; der Resteroehlt sich vom String her selbst (mit fuehrendem Leerzeichen).
            fun route(labelRes: Int, restRes: Int, top: Int, go: () -> Unit) {
                val head = getString(labelRes)
                val sp = android.text.SpannableString("• $head${getString(restRes)}")
                sp.setSpan(object : android.text.style.ClickableSpan() {
                    override fun onClick(v: android.view.View) { dialog?.dismiss(); go() }
                    override fun updateDrawState(ds: android.text.TextPaint) {
                        ds.color = MieziUi.ACCENT
                        ds.isUnderlineText = false
                    }
                }, 2, 2 + head.length, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
                addView(TextView(this@MainActivity).apply {
                    text = sp
                    textSize = 15f
                    setTextColor(MieziUi.INK)
                    setLineSpacing(0f, 1.15f)
                    movementMethod = android.text.method.LinkMovementMethod.getInstance()
                }, LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply { topMargin = top })
            }
            text(R.string.home_battery_intro)
            text(R.string.home_battery_lead, dp(12))
            route(R.string.home_battery_list, R.string.home_battery_android, dp(6)) { openBatteryList() }
            route(R.string.home_battery_app, R.string.home_battery_alt, dp(8)) { openAppDetails() }
            text(R.string.home_battery_note, dp(12))
        }
        // Der Dialog wird hoeher als die Message-Variante – auf kleinen Schaermen
        // sollen die Links erreichbar bleiben.
        val content = ScrollView(this).apply {
            isVerticalScrollBarEnabled = false
            addView(body)
        }
        dialog = android.app.AlertDialog.Builder(this)
            .setTitle(R.string.home_battery)
            .setView(content)
            .setNegativeButton(android.R.string.cancel, null)
            .show()
    }

    /** Die Systemliste „Nicht optimieren" – braucht keine Berechtigung. */
    private fun openBatteryList() {
        try {
            startActivity(Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS))
        } catch (e: Exception) {
            MieziLog.warn("battery settings", e)
            openAppDetails()
        }
    }

    private fun openAppDetails() {
        try {
            startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                                   Uri.parse("package:$packageName")))
        } catch (e: Exception) {
            MieziLog.warn("app details", e)
        }
    }

    companion object {
        private const val REQ_NOTIF = 1
    }
}
