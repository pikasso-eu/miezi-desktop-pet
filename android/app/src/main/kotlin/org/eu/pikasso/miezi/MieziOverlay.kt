package org.eu.pikasso.miezi

import android.content.Context
import android.graphics.Bitmap
import android.annotation.SuppressLint
import android.graphics.PixelFormat
import android.graphics.Point
import android.os.Build
import android.os.Handler
import android.os.SystemClock
import android.os.Looper
import android.util.TypedValue
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.WindowInsets
import android.view.WindowManager
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import java.text.DateFormat
import kotlin.math.abs
import kotlin.math.hypot
import kotlin.math.roundToInt
import kotlin.math.sin
import kotlin.random.Random

/**
 * M2: die Katze als Overlay. Ein View in Sprite-Rahmengroesse, Bewegung per
 * updateViewLayout, 50-ms-Takt wie auf dem Desktop.
 *
 * Enthaelt die volle Tick-Schleife (M3): next_behavior, walk, sleep+Zzz, Extras.
 * M4: Etagen aus echten WindowInsets – unten steht sie auf der Navigationsleiste,
 * oben haengt sie unter der Statusbar (Körper zur Bildschirmmitte, Bitmap kopfueber);
 * Tastatur offen + Etage unten -> Rueckzug nach oben; Rotation -> Reise-Neuberechnung.
 *
 * Sparsam seit dem Review (A.3-2): Der Takt haelt an, wenn der Bildschirm aus ist
 * oder die Katze versteckt wird, im Sitzen und Schlafen laeuft er mit 10 Hz statt
 * 20 Hz, Bild wird nur gesetzt wenn es sich aendert, und das Fenster nur bewegt
 * wenn sie wirklich woanders steht. Der Rahmen endet am Körper – die durchsichtige
 * Flaeche ueber dem Kopf ( fuer Zzz und Herz) schluckt keine Taps mehr, solange kein
 * Effekt laeuft (B.2-2).
 */
@SuppressLint("ClickableViewAccessibility")   // die Katze ist ein gemaltes Overlay, kein Bedienelement
                                          // (Barrierefreiheit spielt auf den App-Seiten)
class MieziOverlay(private val context: Context,
                   private val onShownChanged: () -> Unit = {}) {

    private val wm = context.getSystemService(WindowManager::class.java)
    private val handler = Handler(Looper.getMainLooper())
    private val timeFmt: DateFormat = DateFormat.getTimeInstance(DateFormat.SHORT)

    // ---------------------------------------------------------------- Figurendaten
    // M5: Figur, Farbe, Groesse, Etage und Oben-Stand kommen aus den Prefs –
    // Menue, Notification und Einstellungen-Seite schreiben dorthin, applySettings()
    // holt alles zurueck ins laufende Overlay.
    private var charId = "schwarz"
    private var colorNow: String? = null
    private lateinit var ch: CharacterDef
    private lateinit var looks: Map<String, Look>
    private lateinit var baseLook: Look
    private lateinit var look: Look

    init {
        loadCharacter("schwarz")
    }

    private fun loadCharacter(id: String) {
        val a = CharacterCache.assets(context, id)      // parsen und merken tut der Cache
        charId = id
        ch = a.ch
        looks = a.looks
        baseLook = a.looks.getValue("std")
        colorNow = Prefs.color(context).ifEmpty { null }
        look = CharacterCache.baseLook(context, id, colorNow)
    }

    /** Alle Prefs ins laufende Overlay holen; groessen-/farbenanderungen clearn den Frame-Cache. */
    fun applySettings() {
        var geom = false
        val cid = Prefs.character(context)
        if (cid != charId) { loadCharacter(cid); geom = true }
        val col = Prefs.color(context).ifEmpty { null }
        if (col != colorNow) {
            look = CharacterCache.baseLook(context, cid, col); colorNow = col; geom = true
        }
        val sc = when (Prefs.size(context)) { "klein" -> 2; "gross" -> 6; else -> 4 }
        if (sc != scale) { scale = sc; geom = true }
        if (geom) {
            frames.clear()                          // Cache-Keys fuehren Figur/Farbe/Groesse nicht
            lastKey = null                          // sonst bleibt das alte Bild auf dem Schirm
            forgetLayout()
            params.width = frameW
            startTravel()                           // neue Fuesse auf der Etage, x wird geklemmt
        }
        floor = Prefs.floor(context)               // surfKey-Zweig in step() loest die Reise aus
        topStyle = Prefs.topStyle(context)
        // Vollbild-Schalter an/aus: sofort neu bewerten – sonst bleibt sie weg,
        // obwohl der Nutzer den Rueckzug gerade abgestellt hat.
        hideOnFullscreen = Prefs.fullscreenHide(context)
        hiddenByFullscreen = hideOnFullscreen && statusBar == 0 && navBar == 0
        applyVisibility()
    }

    private var scale = 4                       // Android "mittel" = std x4 (Plan Kap. 2)
    private val frameW get() = look.W * scale
    private val frameH get() = look.h * scale
    private val bodyH get() = look.bodyH * scale        // ohne das Kopfband fuer Zzz und Herz
    private val fxPx get() = look.fxH * scale
    private val unit get() = frameW / 40f      // Bewegungseinheit = 1/40 Koerperbreite

    private var screen: Point = realSize()

    // ---------------------------------------------------------------- Etagen (M4)
    // Echtes WindowInsets statt navigation_bar_height-Schaetzung. OBEN haengt der
    // Körper UNTER der Statusbar-Linie (auf dem Kopf, zur Bildschirmmitte);
    // UNTEN steht er auf der Navigationsleisten-Oberkante. Tastatur offen +
    // Etage unten -> Rueckzug auf die obere Etage (Plan Kap. 5, ANeko-Problem).
    private var statusBar = 0
    private var navBar = 0
    private var floor = "bottom"              // M5: Einstellung; M4 per Notification umschaltbar
    private var topStyle = "upright"          // oben: "upright" (Kopf in die Statusbar) oder "hang" (Fledermaus)
    private var hideOnFullscreen = false      // Einstellung: im echten Vollbild abtreten (standardmaessig aus)
    private var kbOpen = false
    private val effFloor: String get() = if (kbOpen && floor == "bottom") "top" else floor
    private val hangingTop: Boolean get() = effFloor == "top" && topStyle == "hang"
    private var surfKey = ""                  // wie surf_key auf dem Desktop: Wechsel -> Reise

    /** Fuss-Linie der aktuellen Etage. */
    private fun floorLine() = if (effFloor == "top") statusBar else screen.y - navBar

    /** Frame-Oberkante. Der Huepfer (yoff, negativ) geht immer von den FUessen
     *  Richtung Kopf: unten und aufrecht oben nach oben (oben kurz aus dem
     *  Bildschirm raus), im Fledermaus-Modell Richtung Bildschirmmitte. Im
     *  Fledermaus-Modell ist der Frame gespiegelt, Zeile 0 = Fusslinie: sie
     *  haengt an der echten Bildschirmsoberkante (y=0), nicht unter der Statusbar. */
    private fun frameTop(yoff: Int = 0) = when {
        hangingTop -> -yoff
        effFloor == "top" -> -(look.fxH * scale) + yoff
        else -> floorLine() - frameH + yoff
    }

    /** Laeuft NICHT ueber den Insets-Listener des Overlay-Fensters: Overlays
     *  schweben ueber den Bars und bekommen dafuer null Insets zurueck (auf dem
     *  Geraet bewiesen). Quelle ist currentWindowMetrics – die echten Balken der
     *  Anzeige, unabhaengig vom eigenen Fenster.
     *  Randvoll gefuellte Balken = ein App zeichnet vollbildlich (Video, Spiel) ->
     *  Miezi tritt zurueck, bis der Rahmen wieder da ist (B.3-2). */
    private fun refreshInsets() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            val wi = wm.currentWindowMetrics.windowInsets
            val bars = wi.getInsets(WindowInsets.Type.systemBars())
            val ime = wi.getInsets(WindowInsets.Type.ime()).bottom
            statusBar = bars.top
            navBar = bars.bottom
            kbOpen = ime > 300
            MieziLog.debug("cwInsets status=$statusBar nav=$navBar ime=$ime kb=$kbOpen")
            // Nur auf Wunsch: „vollbildlich" ist heute die Norm (edge-to-edge zeichnet
            // fast jede App) – gezaehlt wird erst, wenn beide Balken wirklich weg sind.
            hiddenByFullscreen = hideOnFullscreen && statusBar == 0 && navBar == 0
        } else {
            statusBar = dimen("status_bar_height")
            navBar = dimen("navigation_bar_height")
        }
    }

    /** Nur fuer Android 9 und 10 noetig: die Balkhoehe heisst im Framework nach
     *  Namen, nicht nach Id – ab API 30 nimmt currentWindowMetrics den Umweg ab. */
    @SuppressLint("DiscouragedApi")
    private fun dimen(name: String): Int {
        val id = context.resources.getIdentifier(name, "dimen", "android")
        return if (id > 0) context.resources.getDimensionPixelSize(id) else 0
    }

    // ---------------------------------------------------------------- Sichtbarkeit
    // Vier Gruende, die Katze nicht zu zeigen: der Dienst hat sie ausgeklinkt
    // (attached), der Nutzer hat „Kurz verstecken" gewaehlt, eine App ist im
    // Vollbild (nur wenn zugeschaltet), oder der Bildschirm ist aus (dann ruht
    // auch der Takt).
    private var attached = false
    private var shown = false
    private var hiddenByUser = false
    private var hiddenByFullscreen = false
    private val wantShown get() = attached && !hiddenByUser && !hiddenByFullscreen

    /** „Kurz verstecken" aus Menue oder Meldung: bis `hideUntil` bleibt sie weg. */
    fun hideFor(minutes: Int) {
        Prefs.setHideUntil(context, System.currentTimeMillis() + minutes * 60_000L)
        hiddenByUser = true
        applyVisibility()
        scheduleUnhide()
        Toast.makeText(context, context.getString(R.string.hide_toast,
                MieziUi.charName(context, charId),
                timeFmt.format(java.util.Date(Prefs.hideUntil(context)))),
                Toast.LENGTH_SHORT).show()
        onShownChanged()
    }

    /** Vorzeitig zurueck: der Knopf in der Meldung und auf der Startseite. */
    fun showAgain() {
        Prefs.setHideUntil(context, 0L)
        hiddenByUser = false
        applyVisibility()
        onShownChanged()
    }

    private val unhide = Runnable {
        Prefs.setHideUntil(context, 0L)
        hiddenByUser = false
        applyVisibility()
        onShownChanged()
    }

    private fun scheduleUnhide() {
        handler.removeCallbacks(unhide)
        val left = Prefs.hideUntil(context) - System.currentTimeMillis()
        if (hiddenByUser && left > 0) handler.postDelayed(unhide, left)
    }

    /** Sichtbarkeit und Takt in einen konsistenten Zustand bringen. */
    private fun applyVisibility() {
        if (wantShown == shown) return
        if (wantShown) {
            refreshInsets()
            if (!wantShown) return
            params.width = frameW
            params.height = if (shownFx) frameH else bodyH
            try {
                wm.addView(view, params)
            } catch (e: Exception) {
                MieziLog.warn("addView", e)
                return
            }
            shown = true
            forgetLayout()
            layout()
            startTravel()                   // zurueck auf die Etage, x wird eingeklemmt
            startTick()
        } else {
            stopTick()
            flushStats()
            try {
                wm.removeView(view)
            } catch (e: IllegalArgumentException) {
                MieziLog.warn("removeView", e)
            }
            shown = false
            // Der Takt ist tot – aber jemand muss weiter beobachten, wann die Katze
            // zurueck darf. Ohne den Waechter schliefe er seinen eigenen Tod.
            if (attached && hiddenByFullscreen) startWatch()
        }
    }

    // ---------------------------------------------------------------- Zustand (Namen wie in miezi_linux.py)
    private var t = 0
    private var state = "sit"
    private var stateUntil = 0
    private var x = 0f
    private var y = 0f
    private var facingLeft = Random.nextBoolean()
    private var hopT = -1
    private var fx: String? = null
    private var fxUntil = 0
    private var extra: List<String>? = null   // laufendes Sitz-Extra (Putzen, Gaehnen, …)
    private var extraI = 0
    private var travelFromX = 0f
    private var travelFromY = 0f
    private var travelToX: Float? = null       // null = senkrecht auf die Etage; Wert = Sprung zur Seite
    private var travelP = 0f
    private var travelSteps = 0f
    private var travelArc = 0f
    private var lastTapT = -1000               // zweiter kurzer Klick innerhalb 0,3–2 s -> Wegspringen
    private var lastJumpDir = 0f               // Richtung des letzten Fluchtsprungs (0 = keine)
    private var dragging = false

    // ---------------------------------------------------------------- Statistik (Gamification)
    private var distPx = Prefs.distPx(context)
    private var sleepTicks = Prefs.sleepTicks(context)
    private var pets = Prefs.pets(context)
    private var drags = Prefs.drags(context)
    private var lastFlushMs = 0L

    /** Nach "Zaehler zuruecksetzen" in den Einstellungen: die laufenden Werte neu lesen,
     *  sonst wuerde der 5-s-Flush die Zuruecksetzung mit den Speicherwerten ueberschreiben. */
    fun reloadStats() {
        distPx = Prefs.distPx(context)
        sleepTicks = Prefs.sleepTicks(context)
        pets = Prefs.pets(context)
        drags = Prefs.drags(context)
    }

    // Laufweg nur bei hellem Bildschirm: nachts unsichtbar durchs Dunkle laufen
    // und dabei Meter zaehlen waere geschummelt. Bei dunklem Bildschirm ruht auch
    // der Takt – die Katze steht still, solange niemand hinsieht (A.3-2).
    private var screenOn = true
    private val screenReceiver = object : android.content.BroadcastReceiver() {
        override fun onReceive(c: Context, i: android.content.Intent) {
            screenOn = i.action != android.content.Intent.ACTION_SCREEN_OFF
            if (!screenOn) { stopTick(); stopWatch() }
            else if (wantShown) startTick()
            else if (attached && hiddenByFullscreen) startWatch()
        }
    }

    private fun flushStats() {
        lastFlushMs = SystemClock.elapsedRealtime()
        Prefs.setDistPx(context, distPx)
        Prefs.setSleepTicks(context, sleepTicks)
        Prefs.setPets(context, pets)
        Prefs.setDrags(context, drags)
    }
    private var longPressFired = false
    private val longPress = Runnable {
        longPressFired = true
        showMenu()
    }

    // ---------------------------------------------------------------- View
    private val view = ImageView(context)
    private val params = WindowManager.LayoutParams(
        frameW, frameH,
        WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
        WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
            WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL or
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN or
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,   // negatives y: Kopf ueber der Statusbar (Variante A)
        PixelFormat.TRANSLUCENT,
    ).apply { gravity = Gravity.TOP or Gravity.START }

    private val dragSlopPx = TypedValue.applyDimension(
        TypedValue.COMPLEX_UNIT_DIP, 6f, context.resources.displayMetrics)

    private val frames = HashMap<String, Bitmap>()

    /** Der Schluessel eines Bildes: alles, was die Bitmap veraendert. Mit `fx` auch
     *  der Effekt – ohne Effekt wird der Rahmen beschnitten, das ist ein anderes Bild. */
    private fun frameKey(name: String, facing: Boolean, fxNow: String?, phase: Int) =
        "$name/$facing/$fxNow/$phase/$hangingTop/${fxNow != null}"

    /** Ein Einzelbild als Bitmap, im Cache wie Pet.frames auf dem Desktop.
     *  Auf der oberen Etage haengt die Katze kopfueber -> Zeilen des Frames gespiegelt.
     *  Laeuft kein Effekt, fehlt das Kopfband: der Rahmen ist koerpergross, und ueber
     *  dem Kopf liegt nichts mehr, das Tips der App unter ihr verschluckt (B.2-2). */
    private fun frame(name: String, facing: Boolean, fxNow: String? = null, phase: Int = 0): Bitmap {
        val hang = hangingTop
        val showFx = fxNow != null
        val key = frameKey(name, facing, fxNow, phase)
        frames[key]?.let { return it }
        val grid = Sprites.compose(look, name, facing, fxNow, phase)
        var argb = Sprites.gridToArgb(grid, scale, look.palette)
        if (hang) argb = flipRows(argb)
        val top = if (showFx || hang) 0 else fxPx        // hangend liegt das Band unten
        val h = if (showFx) frameH else bodyH
        val bmp = Bitmap.createBitmap(frameW, h, Bitmap.Config.ARGB_8888)
        bmp.setPixels(argb, top * frameW, frameW, 0, 0, frameW, h)
        frames[key] = bmp
        return bmp
    }

    private fun flipRows(argb: IntArray): IntArray {
        val out = IntArray(argb.size)
        for (row in 0 until frameH)
            System.arraycopy(argb, row * frameW, out, (frameH - 1 - row) * frameW, frameW)
        return out
    }

    /** Das Bild nur tauschen, wenn ein anderes gemeint ist – nicht jeden Tick. */
    private var lastKey: String? = null
    private var shownFx = true

    private fun drawFrame(name: String, facing: Boolean, fxNow: String? = null, phase: Int = 0) {
        val key = frameKey(name, facing, fxNow, phase)
        if (key == lastKey) return
        lastKey = key
        shownFx = fxNow != null
        view.setImageBitmap(frame(name, facing, fxNow, phase))
    }

    fun show() {
        applySettings()                             // Figur/Farbe/Groesse/Etage aus den Prefs
        // Begruessung wie auf dem Desktop: erscheint mitten auf dem Schirm und huepft auf ihren Platz
        x = (screen.x - frameW) / 2f
        y = (screen.y - frameH) / 2f
        startTravel()
        drawFrame(ch.jump[0], facingLeft)
        view.setOnTouchListener(onTouch)
        if (Prefs.statsSince(context) == 0L)                 // Miezis Geburtstag: heute
            Prefs.setStatsSince(context, System.currentTimeMillis())
        val pm = context.getSystemService(Context.POWER_SERVICE) as android.os.PowerManager
        screenOn = pm.isInteractive
        val filter = android.content.IntentFilter().apply {
            addAction(android.content.Intent.ACTION_SCREEN_ON)
            addAction(android.content.Intent.ACTION_SCREEN_OFF)
        }
        context.registerReceiver(screenReceiver, filter)      // lauffaehig ohne Berechtigung
        // Wer vor dem Neustart „Kurz verstecken" gewaehlt hat, bleibt weg – die Frist laeuft weiter.
        if (Prefs.hideUntil(context) > System.currentTimeMillis()) hiddenByUser = true
        else Prefs.setHideUntil(context, 0L)
        attached = true
        refreshInsets()
        applyVisibility()
        scheduleUnhide()
    }

    fun hide() {
        attached = false
        stopTick()
        stopWatch()
        handler.removeCallbacks(longPress)
        handler.removeCallbacks(unhide)
        try {
            context.unregisterReceiver(screenReceiver)
        } catch (e: IllegalArgumentException) {
            MieziLog.warn("unregisterReceiver", e)
        }
        flushStats()
        menuDialog?.dismiss()
        menuDialog = null
        applyVisibility()
    }

    // ---------------------------------------------------------------- Tick
    /** Der Takt haelt an, wenn die Katze nicht zu sehen ist oder der Bildschirm aus ist. */
    private var ticking = false
    private var tickMs = TICK_MS
    private var tickStep = 1                    // in 50-ms-Einheiten: 1 = 20 Hz, 2 = 10 Hz
    private var lastInsetsMs = 0L

    private fun startTick() {
        if (ticking || !wantShown || !screenOn) return
        stopWatch()
        ticking = true
        handler.postDelayed(ticker, tickMs)
    }

    private fun stopTick() {
        ticking = false
        handler.removeCallbacks(ticker)
    }

    /** Traegt ein Vollbild die Katze vom Schirm, hoelt ein langsamer Waechter die
     *  Insets ab (alle 2 s) und holt sie zurueck, sobald der Rahmen wieder da ist.
     *  Teurer als der Takt ist das nicht – es ist ja genau ein Insets-Abholen. */
    private var watching = false

    private fun startWatch() {
        if (watching || !screenOn) return
        watching = true
        handler.postDelayed(watcher, WATCH_MS)
    }

    private fun stopWatch() {
        watching = false
        handler.removeCallbacks(watcher)
    }

    private val watcher = object : Runnable {
        override fun run() {
            if (!watching) return
            refreshInsets()
            if (wantShown) applyVisibility() else handler.postDelayed(this, WATCH_MS)
        }
    }

    private val ticker = object : Runnable {
        override fun run() {
            if (!ticking) return
            try {
                step()
            } catch (e: Exception) {  // nie die Schleife sterben lassen – aber hoeren
                MieziLog.warn("tick", e)
            }
            if (ticking) handler.postDelayed(this, tickMs)
        }
    }

    private fun step() {
        t += tickStep
        if (SystemClock.elapsedRealtime() - lastFlushMs > 5_000) flushStats()   // alle 5 s in die Prefs
        var yoff = 0
        var fxNow: String? = null
        var phase = 0
        var name: String

        if (state != "sit") extra = null          // Extras sterben, sobald sie aufsteht
        if (startleCooldown > 0) startleCooldown--
        val maxRel = (screen.x - frameW).toFloat()

        // alle 2 s: Insets neu abholen, Rotation prüfen (wie `t % 40` beim Monitor-Poll)
        if (SystemClock.elapsedRealtime() - lastInsetsMs > 2_000) {
            lastInsetsMs = SystemClock.elapsedRealtime()
            refreshInsets()
            val s = realSize()
            if (s.x != screen.x || s.y != screen.y) {
                screen = s
                startTravel()                       // Rotation -> neue Etage, x wird eingeklemmt
            }
            if (wantShown != shown) {              // Vollbild betreten oder verlassen
                applyVisibility()
                return
            }
        }

        if (state == "travel") {
            name = travelStep()
        } else if (state == "drag") {
            if (!dragging) {
                // Geste wurde gekappt (Dialog hat den Touch abgezogen -> ACTION_CANCEL):
                // nie in der Drag-Animation haengen lassen, sondern hinsetzen.
                setState("sit", 10, 30)
                name = ch.sit[0]
            } else {
                name = ch.drag[(t / 6) % ch.drag.size]
            }
        } else {
            // Etagenwechsel (Tastatur, Umschalten) == surf_key-Aenderung -> Reise wie Desktop
            if ("$effFloor/$topStyle" != surfKey) {
                startTravel()
                drawFrame(ch.jump[0], facingLeft)
                return
            }
            if (t >= stateUntil && hopT < 0 && extra == null) nextBehavior()
            if (state == "walk") {
                val fi = (t / ch.walkTicks) % ch.walk.size
                // Gangprofil ueber den Zyklus: die Katzen rollen gleichmaessig (ueberall 1),
                // der Hase schubst in der Luft und kauert fast auf der Stelle. Mittelwert 1,
                // darum bleibt das Tempo – und die Laufstrecke in der Statistik – vergleichbar.
                val step = unit * ch.gait[fi].toFloat()
                x += (if (facingLeft) -1f else 1f) * step              // wie auf dem Desktop
                if (screenOn) distPx += step                          // Statistik: nur am hellen Tag
                if (x <= 0f) { x = 0f; facingLeft = false }           // Rand erreicht -> umdrehen
                else if (x >= maxRel) { x = maxRel; facingLeft = true }
                name = ch.walk[fi]
                if (Random.nextInt(1000) < 4) facingLeft = !facingLeft   // 0,4 % Umkehr-Reflex
            } else if (state == "sleep") {
                // Schlafzeit in 50-ms-Einheiten: im Ruhetakt zählt der Takt doppelt so dick
                sleepTicks += tickStep                              // Statistik: Schlafzeit
                name = ch.sleep[(t / 24) % ch.sleep.size]           // Atmen
                fxNow = "zzz"
                phase = (t / 12) % 3
            } else {
                if (extra == null && ch.extras.isNotEmpty() && hopT < 0 && Random.nextInt(1000) < 6) {
                    val seq = ch.extras.values.toList().random()
                    extra = seq.flatMap { (n, ticks) -> List(ticks) { n } }
                    extraI = 0
                }
                val ex = extra
                name = when {
                    ex != null -> {
                        extraI++
                        if (extraI >= ex.size) extra = null
                        ex[extraI - 1]
                    }
                    t % 70 < 3 -> ch.blink
                    else -> ch.sit[(t / 80) % ch.sit.size]          // mal hierhin, mal dorthin schauen
                }
            }
            if (hopT >= 0) {                       // Freudenhuepfer nach dem Streicheln
                val k = hopT / 10f
                // Desktop: 5*unit (~11 % Koerperhoehe) – auf dem Handy selbst 8*ung zu
                // wenig; 10*unit (~23 %) ist als Freudenhuepfer auch auf 2,7K klar sichtbar.
                yoff = -(sin(k * Math.PI) * 10 * unit).roundToInt()
                hopT = if (hopT < 10) hopT + 1 else -1
                if (hopT > 0) name = ch.hop
            }
            x = x.coerceIn(0f, maxRel)
            y = frameTop(yoff).toFloat()
        }
        if (t < fxUntil && fxNow == null) {        // Herz – nur wenn kein Zzz gerade da ist
            fxNow = "heart"
            phase = (t / 6) % 2
        }
        drawFrame(name, facingLeft, fxNow, phase)
        layout()

        // Im Sitzen und Schlafen aendert sich selten etwas: 10 Hz reichen. Weil `t` in
        // 50-ms-Einheiten weiterzaehlt, bleiben alle Zustandszeiten echtes Wandtempo –
        // nur die Bilder werden duenner gesampelt. Laeuft, springt, huepft oder traegt
        // jemand die Katze, laeuft der Takt mit voller Geschwindigkeit.
        val quiet = state != "travel" && state != "drag" && hopT < 0 && startleCooldown == 0 &&
                    extra == null && t >= fxUntil
        tickStep = if (quiet) 2 else 1
        tickMs = TICK_MS * tickStep
    }

    /** Zustandswechsel wie next_behavior() in miezi_linux.py – sleepy=false (Monitor-Modus). */
    private fun nextBehavior() {
        val roll = Random.nextDouble()
        if (state == "walk") {
            when {
                roll < 0.08 -> setState("sleep", 200, 600)
                roll < 0.7 -> setState("sit", 30, 120)
                else -> { facingLeft = !facingLeft; setState("walk", 40, 160) }
            }
        } else if (state == "sleep") {
            setState("sit", 40, 80)
        } else {
            if (roll < 0.12) {
                setState("sleep", 200, 600)
            } else {
                if (Random.nextDouble() < 0.4) facingLeft = !facingLeft
                setState("walk", 40, 200)
            }
        }
    }

    /** set_state() vom Desktop: stateUntil inklusiv zufaellig. */
    private fun setState(s: String, ticksMin: Int, ticksMax: Int) {
        state = s
        stateUntil = t + Random.nextInt(ticksMin, ticksMax + 1)
    }

    /** Menuepunkt „Schlafen legen“: 30–60 s Doku. */
    fun forceSleep() {
        if (state == "travel" || state == "drag") return
        setState("sleep", 600, 1200)
    }

    /** Etage umschalten (Notification und Menue); die Reise loest der surfKey-Zweig aus. */
    fun toggleFloor() {
        Prefs.setFloor(context, if (floor == "top") "bottom" else "top")
        applySettings()
    }

    /** Groessen wie auf dem Desktop (character/sizes): klein std x2, mittel x4, gross x6. */
    fun setSize(name: String) {
        Prefs.setSize(context, name)
        applySettings()
    }

    /** Menue an der Katze (Desktop-Rechtsklick nachempfunden). Kein PopupMenu:
     *  das klebt am Overlay-Fenster und wandert mit der Katze mit – unten rutscht
     *  es hinter die Navigationsleiste, bei Reise laeuft es rechts aus dem Bild.
     *  Darum ein zentriertes Dialog-Fenster – als warme Creme-Karte im Miezi-Design
     *  (MieziUi): Kopfband, Emoji-Reihen mit Ripple, Abhaken beim aktiven Wert. */
    private var menuDialog: android.app.AlertDialog? = null
    private fun showMenu() {
        val c = context
        val content = LinearLayout(c).apply {
            orientation = LinearLayout.VERTICAL
            background = MieziUi.rounded(c, 20f, MieziUi.CARD)
        }
        fun row(icon: String, label: String, check: Boolean = false, action: () -> Unit) {
            val r = LinearLayout(c).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, MieziUi.dp(c, 52f))
                setPadding(MieziUi.dp(c, 20f), 0, MieziUi.dp(c, 16f), 0)
                isClickable = true
                MieziUi.ripple(this)
                setOnClickListener { action(); menuDialog?.dismiss() }
            }
            r.addView(TextView(c).apply {
                text = icon
                textSize = 17f
                gravity = Gravity.CENTER
                layoutParams = LinearLayout.LayoutParams(MieziUi.dp(c, 30f), LinearLayout.LayoutParams.WRAP_CONTENT)
            })
            r.addView(TextView(c).apply {
                text = label
                textSize = 16f
                setTextColor(MieziUi.INK)
                layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
                    .apply { marginStart = MieziUi.dp(c, 12f) }
            })
            if (check) r.addView(TextView(c).apply {
                text = "\u2713"
                textSize = 17f
                setTextColor(MieziUi.ACCENT)
            })
            content.addView(r)
        }
        fun divider() = content.addView(View(c).apply {
            setBackgroundColor(MieziUi.DIVIDER)
            layoutParams = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 1)
                .apply { marginStart = MieziUi.dp(c, 16f); marginEnd = MieziUi.dp(c, 16f) }
        })

        content.addView(TextView(c).apply {
            text = c.getString(R.string.menu_header)
            textSize = 18f
            setTextColor(MieziUi.INK)
            typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL)
            background = MieziUi.roundedTop(c, 20f, MieziUi.CREAM)
            setPadding(MieziUi.dp(c, 20f), MieziUi.dp(c, 16f), MieziUi.dp(c, 20f), MieziUi.dp(c, 12f))
        })
        row(if (floor == "top") "\ud83d\udd3d" else "\ud83d\udd3c",   // Pfeil = Ziel-Etage
            c.getString(R.string.menu_floor_fmt,
                c.getString(if (floor == "top") R.string.floor_bottom else R.string.floor_top))) { toggleFloor() }
        row(if (topStyle == "upright") "\ud83e\udd87" else "\u2b06",
            c.getString(R.string.menu_topstyle_fmt,
                c.getString(if (topStyle == "upright") R.string.topstyle_hang else R.string.topstyle_upright))) {
            Prefs.setTopStyle(context, if (topStyle == "upright") "hang" else "upright")
            // Unten getippt -> sie laeuft hoch und zeigt den neuen Stil
            // (sonst "macht der Punkt nichts", weil der Stil nur oben gilt)
            if (floor == "bottom") Prefs.setFloor(context, "top")
            applySettings()
        }
        divider()
        row("\ud83d\udc31", c.getString(R.string.menu_size_fmt, c.getString(R.string.size_small)), scale == 2) { setSize("klein") }
        row("\ud83d\ude3a", c.getString(R.string.menu_size_fmt, c.getString(R.string.size_mid)), scale == 4) { setSize("mittel") }
        row("\ud83d\udc08", c.getString(R.string.menu_size_fmt, c.getString(R.string.size_big)), scale == 6) { setSize("gross") }
        divider()
        // Beenden gibt es nur noch in App und Notification – an der Katze
        // waere es ein zu leichter Griff fuer unbeabsichtigtes Wegklicken.
        row(if (state == "sleep") "\u2600" else "\ud83d\ude34",
            c.getString(if (state == "sleep") R.string.menu_wake else R.string.menu_sleep)) {
            if (state == "sleep") setState("sit", 10, 30) else forceSleep()
        }
        // Im Weg? Dann tritt sie fuer eine Weile ab – der schnellste Weg, ein Video
        // oder einen Knopf unter ihr frei zu bekommen (B.3-2).
        row("\ud83d\ude48", c.getString(R.string.menu_hide_15)) { hideFor(15) }
        row("\ud83d\udd53", c.getString(R.string.menu_hide_60)) { hideFor(60) }
        divider()
        // Die App-Seite eroeffnet sich wie beim adb-Direktweg: page=settings.
        row("\u2699", c.getString(R.string.menu_more)) {
            c.startActivity(android.content.Intent(c, MainActivity::class.java)
                    .putExtra("page", "settings")
                    .addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK))
        }

        val d = android.app.AlertDialog.Builder(c).setView(content).create()
        d.window?.apply {
            setType(WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY)
            setBackgroundDrawable(android.graphics.drawable.ColorDrawable(0))   // Karte bringt ihren Grund selbst mit
        }
        menuDialog = d
        d.show()
        // Breite erst nach show() setzen – der Dialog legt seine Fensterattribute erst beim Anzeigen fest.
        d.window?.let { w -> w.attributes = w.attributes.apply { width = MieziUi.dp(c, 300f) } }
    }

    /** Reise auf die Etage: Smoothstep + Sinusbogen, Sprungbilder – wie start_travel/_tick. */
    private fun travelStep(): String {
        val tx = (travelToX ?: travelFromX).coerceIn(0f, (screen.x - frameW).toFloat())
        val ty = frameTop(0).toFloat()
        if (travelSteps == 0f) {
            val dist = hypot(tx - travelFromX, ty - travelFromY)
            travelSteps = maxOf(6f, minOf(36f, dist / (6 * unit)))
            travelArc = minOf(30 * unit, dist * 0.35f)
            facingLeft = tx < travelFromX
        }
        travelP = minOf(1f, travelP + 1 / travelSteps)
        val p = travelP
        val e = p * p * (3 - 2 * p)
        // Bogen woelbt sich von der Etage weg: haengend nach unten (+), sonst nach oben (-)
        val arcSign = if (hangingTop) 1f else -1f
        x = travelFromX + (tx - travelFromX) * e
        y = travelFromY + (ty - travelFromY) * e + arcSign * (sin(p * Math.PI) * travelArc).toFloat()
        if (p >= 1f) {
            state = "sit"
            surfKey = "$effFloor/$topStyle"
            stateUntil = t + Random.nextInt(10, 31)     // set_state("sit", 10, 30) wie auf dem Desktop
        }
        val jump = ch.jump
        val k = if (p < 0.15) 0 else if (p > 0.85) 2 else 1
        return jump[minOf(k, jump.size - 1)]
    }

    private fun startTravel(toX: Float? = null) {
        travelToX = toX
        state = "travel"
        travelFromX = x
        travelFromY = y
        travelP = 0f
        travelSteps = 0f
    }

    /** x/y sind Frame-Koordinaten (mit Kopfband); das Fenster selbst bekommt den
     *  beschnittenen Rand. Bewegt wird nur, wenn sich wirklich etwas geaendert hat. */
    private var lastX = Int.MIN_VALUE
    private var lastY = Int.MIN_VALUE
    private var lastH = -1

    private fun forgetLayout() {
        lastX = Int.MIN_VALUE; lastY = Int.MIN_VALUE; lastH = -1
    }

    private fun layout() {
        if (!shown) return
        val px = x.roundToInt()
        val py = (y + if (shownFx || hangingTop) 0f else fxPx.toFloat()).roundToInt()
        val h = if (shownFx) frameH else bodyH
        if (px == lastX && py == lastY && h == lastH) return
        lastX = px; lastY = py; lastH = h
        params.x = px
        params.y = py
        params.height = h
        try {
            wm.updateViewLayout(view, params)
        } catch (e: IllegalArgumentException) {
            MieziLog.warn("layout", e)
        }
    }

    // ---------------------------------------------------------------- Touch
    private var downX = 0f
    private var downY = 0f
    private var startX = 0f
    private var startY = 0f
    private var prevRawX = 0f
    private var prevRawY = 0f
    private var prevEventMs = 0L
    private var startled = false          // schneller Wisch ueber sie -> erschrocken, kein Drag
    private var startleCooldown = 0       // Ticks Ruhe nach dem Erschrecken (hunt.py COOLDOWN)

    private val onTouch = View.OnTouchListener { _, e ->
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                downX = e.rawX; downY = e.rawY; startX = x; startY = y; dragging = false
                prevRawX = e.rawX; prevRawY = e.rawY; prevEventMs = e.eventTime; startled = false
                longPressFired = false
                handler.postDelayed(longPress, 500)      // halten -> Menue wie Rechtsklick
                true
            }
            MotionEvent.ACTION_MOVE -> {
                // Nur echtes Wegziehen bricht das Halten ab – zitternde Finger auf
                // der Katze sollen das Menue nicht verhindern (war: jede Bewegung).
                if (abs(e.rawX - downX) + abs(e.rawY - downY) > dragSlopPx)
                    handler.removeCallbacks(longPress)
                if (!dragging && !startled) {
                    // Android-Uebersetzung von hunt.py Ausweichen: schnelle Maus ueber der
                    // Katze -> erschrocken huepfen und von ihr weg schauen. Hier: schneller
                    // Fingerwisch, der auf ihr beginnt. FAST = 14 px/Tick bei Desktop-unit
                    // 1,55 -> auf Android-unit skaliert (9 * unit px pro Tick).
                    val dt = e.eventTime - prevEventMs
                    if (dt > 0) {
                        val v = hypot(e.rawX - prevRawX, e.rawY - prevRawY) / dt * TICK_MS
                        if (v >= 9 * unit && startleCooldown == 0 && hopT < 0
                            && state != "travel") {
                            startled = true
                            hopT = 0
                            facingLeft = e.rawX > x + frameW / 2f   // von der Hand weg schauen
                            startleCooldown = 160
                        }
                    }
                }
                prevRawX = e.rawX; prevRawY = e.rawY; prevEventMs = e.eventTime
                // Bei offenem Menue nicht mehr greifen koennen (Dialog-Fenster
                // zieht die Touches ohnehin ab, aber sicher ist sicher)
                if (!longPressFired && !startled && !dragging && abs(e.rawX - downX) + abs(e.rawY - downY) > dragSlopPx) {
                    dragging = true
                    state = "drag"
                    hopT = -1
                }
                if (dragging) {
                    x = startX + e.rawX - downX
                    y = startY + e.rawY - downY
                    layout()
                }
                true
            }
            MotionEvent.ACTION_UP -> {
                handler.removeCallbacks(longPress)
                if (longPressFired) {
                    // Menue war offen: kein Herz-Huepfer hinterher
                } else if (dragging) {
                    drags++                                       // Statistik: verschopst
                    // Nah am oberen/unteren Rand abgelegt -> Etage wechselt mit;
                    // die Reise uebernimmt der surfKey-Zweig bzw. startTravel.
                    val cy = y + frameH / 2f
                    if (cy < screen.y * 0.25f) { Prefs.setFloor(context, "top"); floor = "top" }
                    else if (cy > screen.y * 0.75f) { Prefs.setFloor(context, "bottom"); floor = "bottom" }
                    startTravel()          // abgesetzt -> zurueck auf ihre Etage
                } else if (!startled) {
                    if (t - lastTapT in 6..40) {
                        // zweiter oder dritter kurzer Klick: im Weg -> sie springt der
                        // Hand aus. Erstens Richtung Schirmmitte; wer drann bleibt und
                        // weiter tippt, treibt sie in die einmal eingeschlagene Richtung
                        // – bis der Rand kommt, dann dreht sie um. Sooft man nachtippt,
                        // sooft huepft sie.
                        val jump = (20 + Random.nextInt(9)) * unit
                        val max = (screen.x - frameW).toFloat()
                        var dir = lastJumpDir
                        if (dir == 0f ||
                            abs((x + dir * jump).coerceIn(0f, max) - x) < 6 * unit) {
                            val center = (screen.x - frameW) / 2f
                            dir = if (x + frameW / 2f <= center) 1f else -1f
                        }
                        lastJumpDir = dir
                        startTravel(toX = x + dir * jump)
                    } else {
                        lastJumpDir = 0f        // neue Streichelkette: Sprung geht wieder zur Mitte
                        pets++                                    // Statistik: gestreichelt
                        fx = "heart"           // erster Klick: Herz + Huepfer (wie on_release)
                        fxUntil = t + 40
                        hopT = 0
                        extra = null
                        setState("sit", 40, 80)   // wacht auch aus dem Schlaf auf (Desktop on_release)
                    }
                    lastTapT = t
                }
                dragging = false
                startled = false
                true
            }
            MotionEvent.ACTION_CANCEL -> {
                // Der Dialog (oder das System) kappt die laufende Geste. Ohne
                // sauberes Ende wuerde die Katze in der Drag-Animation haengen.
                handler.removeCallbacks(longPress)
                if (dragging) startTravel()     // mitten in der Luft abgebrochen -> zurueck auf die Etage
                dragging = false
                startled = false
                false
            }
            else -> false
        }
    }

    companion object {
        private const val TICK_MS = 50L
        private const val WATCH_MS = 2_000L
    }

    @Suppress("DEPRECATION")
    private fun realSize(): Point =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            wm.currentWindowMetrics.bounds.let { Point(it.width(), it.height()) }
        } else {
            val dm = android.util.DisplayMetrics()
            wm.defaultDisplay.getRealMetrics(dm)
            Point(dm.widthPixels, dm.heightPixels)
        }
}
