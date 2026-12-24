package org.eu.pikasso.miezi

import android.content.Context
import android.graphics.Bitmap
import org.json.JSONObject

/**
 * Einmal gebaut, allen gemeinsam.
 *
 * Die Einstellungen zeichnen bei jeder Berührung neu und riefen dabei viermal
 * `catHero()` – jedes Mal 97 KB Sprite-JSON lesen, Palette umfärben, Bitmap bauen.
 * Auf schwachen Geräten ruckelte darum jeder Tipp auf einen Farbteller. Ebenso las
 * das Overlay beim Figurenwechsel die JSON erneut, obwohl die Activity sie längst
 * hielt. Diese Datei ist der eine Ort: Figuren, umgefärbte Looks und fertige
 * Vorschaubilder hängen hier, Overlay und Activity teilen sie sich.
 */
object CharacterCache {

    /** Parsedaten einer Figur: Zustandsmaschine-Listen und die Looks. */
    class Assets(val ch: CharacterDef, val looks: Map<String, Look>)

    private const val MAX_LOOKS = 64
    private const val MAX_HEROES = 48

    private val chars = HashMap<String, Assets>()
    private val looks = HashMap<String, Look>()          // "figur|farbe" -> Grund-Look
    private val heroes = HashMap<String, Bitmap>()       // "figur|farbe|bild|scale|blick"

    fun assets(c: Context, id: String): Assets = chars.getOrPut(id) {
        val o = JSONObject(c.assets.open("sprites/$id.json").bufferedReader().use { it.readText() })
        Assets(CharacterDef.parse(o.getJSONObject("character")), Look.parseLooks(o.getJSONObject("looks")))
    }

    /** Der Grund-Look ("std") einer Figur, in der gewählten Fellfarbe – einmal umgefärbt. */
    fun baseLook(c: Context, id: String, color: String?): Look {
        val key = "$id|${color ?: ""}"
        looks[key]?.let { return it }
        val a = assets(c, id)
        val l = Sprites.recolorLook(a.ch, a.looks, a.looks["std"] ?: a.looks.values.first(), color)
        if (looks.size >= MAX_LOOKS) looks.clear()
        looks[key] = l
        return l
    }

    /** Miezi als echtes Sprite-Bild für Startseite, Figurenkarten und Farbmischer. */
    fun hero(c: Context, sprite: String = "sit1", scale: Int = 7, facingLeft: Boolean = false,
             charId: String = "schwarz", color: String? = null): Bitmap {
        val key = "$charId|${color ?: ""}|$sprite|$scale|$facingLeft"
        heroes[key]?.let { return it }
        val a = assets(c, charId)
        val look = baseLook(c, charId, color)
        // Die Orange Katze heißt ihr Sitzbild `sit` statt `sit1` und hat keinen Sprung –
        // darum mit Rückfallkette bis zum ersten vorhandenen Rahmen.
        val frame = listOf(sprite, sprite.trimEnd { it.isDigit() }, "sit1", "sit")
            .firstOrNull { look.sprites.containsKey(it) }
            ?: look.sprites.keys.first()
        val w = look.W * scale
        val h = look.h * scale
        val argb = Sprites.gridToArgb(Sprites.compose(look, frame, facingLeft), scale, look.palette)
        val bmp = Bitmap.createBitmap(argb, 0, w, w, h, Bitmap.Config.ARGB_8888)
        if (heroes.size >= MAX_HEROES) heroes.clear()      // grobe, billige Altersvorsorge
        heroes[key] = bmp
        return bmp
    }
}
