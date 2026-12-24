package org.eu.pikasso.miezi

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.widget.TextView

/**
 * Kleines Design-Kit fuer alle Miezi-Fenster (Onboarding, Hauptbildschirm,
 * Kater-Menue): warmes Creme wie Miezis Fellfarbe, tintenschwarzer Text,
 * Bernstein als Akzent. Bewusst nur Framework – kein AndroidX.
 */
object MieziUi {
    const val PAPER   = 0xFFFBF6ECL.toInt()   // Seitenhintergrund
    const val CARD    = 0xFFFFFDF8L.toInt()   // Karten
    const val CREAM   = 0xFFE6D2A6L.toInt()   // Fellfarbe "Creme" (wie Launcher-Hintergrund)
    const val INK     = 0xFF35302BL.toInt()   // Text
    const val MUTED   = 0xFF7A6E5E.toInt()   // Sekundaertext

    /** Bernstein, aber abgedunkelt: weißer Text darauf erreicht 5,2:1, dunkler Text
     *  auf der Creme 4,9:1. Das helle `#C9913F` schaffte nur 2,8:1 – TalkBack-Nutzer
     *  und jede WCAG-Prüfung fanden das zu dünn (Review B.3-5). */
    const val ACCENT  = 0xFF8F6420.toInt()    // Bernstein dunkel: Primaerbuttons, Links
    const val OK      = 0xFF5B8E4EL.toInt()
    const val BAD     = 0xFFC4574AL.toInt()
    const val DIVIDER = 0xFFEADFC9L.toInt()

    fun dp(c: Context, v: Float) =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, c.resources.displayMetrics).toInt()

    /** Figurenname: die Id kommt aus dem Sprite, der Name ist App-Text (mehrsprachig).
     *  Unbekannte Ids (künftiger Elefant) fallen auf das JSON-label zurück. */
    fun charName(c: Context, id: String): String {
        val res = mapOf("schwarz" to R.string.char_schwarz,
                        "orange" to R.string.char_orange,
                        "esel" to R.string.char_esel)[id]
        if (res != null) return c.getString(res)
        return try {
            CharacterCache.assets(c, id).ch.label
        } catch (e: Exception) {
            MieziLog.warn("charName($id)", e)
            id
        }
    }

    fun rounded(c: Context, radiusDp: Float, color: Int, strokeDp: Int = 0, strokeColor: Int = DIVIDER) =
        GradientDrawable().apply {
            shape = GradientDrawable.RECTANGLE
            cornerRadius = dp(c, radiusDp).toFloat()
            setColor(color)
            if (strokeDp > 0) setStroke(dp(c, strokeDp.toFloat()), strokeColor)
        }

    /** Karte mit nur oben abgerundeten Ecken (Menue-Kopfband). */
    fun roundedTop(c: Context, radiusDp: Float, color: Int): GradientDrawable {
        val r = dp(c, radiusDp).toFloat()
        return GradientDrawable().apply {
            shape = GradientDrawable.RECTANGLE
            cornerRadii = floatArrayOf(r, r, r, r, 0f, 0f, 0f, 0f)
            setColor(color)
        }
    }

    private fun tint(color: Int, alpha: Int) = (color and 0x00FFFFFF) or (alpha shl 24)

    /** Regenbogen-Teller fuer den "Eigene Farbe"-Punkt in der Fellfarben-Reihe.
     *  Der Sweep-Konstruktor von GradientDrawable ist im SDK-36-Stub verschwunden –
     *  darum ein winziger eigener Drawable mit SweepGradient-Pinsel. */
    fun rainbow(c: Context) = object : android.graphics.drawable.Drawable() {
        private val paint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            shader = android.graphics.SweepGradient(
                0f, 0f,
                intArrayOf(0xFFC9913F.toInt(), 0xFFD0732E.toInt(), 0xFF7A5232.toInt(),
                          0xFF6C7C98.toInt(), 0xFF8C8C94.toInt(), 0xFFE6D2A6.toInt(),
                          0xFFC9913F.toInt()), null)
        }
        override fun draw(cv: android.graphics.Canvas) =
            cv.drawOval(bounds.left.toFloat(), bounds.top.toFloat(),
                        bounds.right.toFloat(), bounds.bottom.toFloat(), paint)
        override fun setAlpha(a: Int) {}
        override fun setColorFilter(cf: android.graphics.ColorFilter?) {}
        override fun getOpacity() = android.graphics.PixelFormat.TRANSLUCENT
    }

    /** Klickflaechen bekommen den Ripple des OS-Themas. */
    fun ripple(v: View) {
        val tv = TypedValue()
        v.context.theme.resolveAttribute(android.R.attr.selectableItemBackground, tv, true)
        if (tv.resourceId != 0) v.foreground = v.context.getDrawable(tv.resourceId)
    }

    /** Primaerknopf: bernsteinfarbene Pille, weiss bedruckt. */
    fun button(c: Context, label: String, onClick: () -> Unit) = TextView(c).apply {
        text = label
        textSize = 17f
        setTextColor(0xFFFFFFFF.toInt())
        gravity = Gravity.CENTER
        background = rounded(c, 28f, ACCENT)
        setPadding(dp(c, 36f), dp(c, 16f), dp(c, 36f), dp(c, 16f))
        ripple(this)
        setOnClickListener { onClick() }
    }

    /** Sekundaerknopf: nur Text, gedeckt. */
    fun flatButton(c: Context, label: String, onClick: () -> Unit) = TextView(c).apply {
        text = label
        textSize = 16f
        setTextColor(MUTED)
        gravity = Gravity.CENTER
        setPadding(dp(c, 20f), dp(c, 14f), dp(c, 20f), dp(c, 14f))
        ripple(this)
        setOnClickListener { onClick() }
    }

    /** Status-Pille. Pflicht: „✓ Gewährt" / „✗ Noch nicht" (grün/rot).
     *  Optionale Punkte (Akku, Meldungen) bekommen statt der roten „Noch nicht"-Pille
     *  ein graues „Aus" – sie sind ja nicht kaputt, nur nicht eingeschaltet (B.3-6). */
    fun pill(c: Context, ok: Boolean, textOk: String, textBad: String, optional: Boolean = false) =
        TextView(c).apply {
            val color = when {
                ok -> OK
                optional -> MUTED
                else -> BAD
            }
            text = if (ok) "\u2713 $textOk" else if (optional) textBad else "\u2717 $textBad"
            textSize = 14f
            setTextColor(color)
            background = rounded(c, 15f, tint(if (ok) OK else if (optional) MUTED else BAD, 0x22))
            setPadding(dp(c, 13f), dp(c, 6f), dp(c, 13f), dp(c, 6f))
        }

    fun title(c: Context, text: String) = TextView(c).apply {
        this.text = text
        textSize = 30f
        setTextColor(INK)
        typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL)
        gravity = Gravity.CENTER
        setPadding(0, dp(c, 22f), 0, dp(c, 14f))
    }

    fun body(c: Context, text: String) = TextView(c).apply {
        this.text = text
        textSize = 17f
        setTextColor(MUTED)
        setLineSpacing(dp(c, 5f).toFloat(), 1f)
    }

    /** Miezi als echtes Sprite-Bild (kein Mockup): sitzt bzw. springt aus den
     *  Sprite-Assets – dieselben Daten, aus denen die Overlay-Katze gezeichnet wird.
     *  Die Orange Katze heisst ihr Sitzbild `sit` statt `sit1` und hat keinen Sprung –
     *  darum mit Rueckfallkette bis zum ersten vorhandenen Rahmen. */
    fun catHero(c: Context, sprite: String = "sit1", scale: Int = 7,
                facingLeft: Boolean = false, charId: String = "schwarz",
                color: String? = null): Bitmap =
        CharacterCache.hero(c, sprite, scale, facingLeft, charId, color)
}
