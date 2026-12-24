package org.eu.pikasso.miezi

import org.json.JSONObject

/**
 * Port von common/characters.py – Bildzusammenbau (compose) und Umfaerben
 * (recolor) – sowie die Raster->ARGB-Uebersetzung von grid_to_photo/zoom.
 *
 * Bewusst FREI von Android-Klassen: alles laeuft als reine JVM-Unit-Tests
 * gegen die Golden-PNGs aus tools/gen_android_golden.py. Die Umwandlung in
 * ein android.graphics.Bitmap ist danach ein Einzeiler (setPixels).
 *
 * Parity-Regeln: Python-rund() ist Bankerunden -> Math.rint; colorsys-Formel
 * wortgetreu; Posen-/Extras-Reihenfolgen deterministisch sortiert.
 */

/** Eine Sprite-Ansicht ("Look"): Geometrie, Palette, Bilder, Effekte – wie SETS[*] in common/sprites. */
class Look(
    val W: Int,
    val bodyH: Int,
    val fxH: Int,
    val palette: Map<Char, String>,
    val head: Map<String, IntArray>?,
    val fxCol: Map<String, Int>?,
    val sprites: Map<String, List<String>>,
    val fx: Map<String, List<String>>,
) {
    val h: Int get() = bodyH + fxH

    fun withPaletteAndSprites(pal: Map<Char, String>, spr: Map<String, List<String>>): Look =
        Look(W, bodyH, fxH, pal, head, fxCol, spr, fx)

    companion object {
        fun parse(o: JSONObject): Look {
            val pal = LinkedHashMap<Char, String>()
            for (k in o.getJSONObject("PALETTE").keys()) {
                pal[k[0]] = o.getJSONObject("PALETTE").getString(k)
            }
            val head = if (o.has("HEAD")) {
                val h = LinkedHashMap<String, IntArray>()
                val ho = o.getJSONObject("HEAD")
                for (k in ho.keys()) h[k] = intArrayOf(ho.getJSONArray(k).getInt(0), ho.getJSONArray(k).getInt(1))
                h
            } else null
            val fxCol = if (o.has("FX_COL")) {
                val c = LinkedHashMap<String, Int>()
                val co = o.getJSONObject("FX_COL")
                for (k in co.keys()) c[k] = co.getInt(k)
                c
            } else null
            return Look(
                o.getInt("W"), o.getInt("BODY_H"), o.getInt("FX_H"), pal, head, fxCol,
                stringLists(o.getJSONObject("SPRITES")), stringLists(o.getJSONObject("FX")),
            )
        }

        fun parseLooks(o: JSONObject): Map<String, Look> {
            val out = LinkedHashMap<String, Look>()
            for (k in o.keys()) out[k] = parse(o.getJSONObject(k))
            return out
        }

        private fun stringLists(o: JSONObject): Map<String, List<String>> {
            val out = LinkedHashMap<String, List<String>>()
            for (k in o.keys()) {
                val arr = o.getJSONArray(k)
                out[k] = (0 until arr.length()).map { arr.getString(it) }
            }
            return out
        }
    }
}

/** CHARACTER-Meta einer Figur (common/sprites/<id>.py), Defaults schon aus dem JSON. */
class CharacterDef(
    val label: String,
    val fur: List<String>?,
    val walk: List<String>,
    val walkTicks: Int,
    val sit: List<String>,
    val blink: String,
    val sleep: List<String>,
    val jump: List<String>,
    val drag: List<String>,
    val hop: String,
    val extras: Map<String, List<Pair<String, Int>>>,
    /** Wie weit x pro Tick je Laufbild vorrückt; immer so lang wie [walk], Mittelwert 1. */
    val gait: List<Double>,
) {
    companion object {
        fun parse(o: JSONObject): CharacterDef {
            val fur = if (o.has("fur")) (0 until o.getJSONArray("fur").length()).map { o.getJSONArray("fur").getString(it) } else null
            val ex = LinkedHashMap<String, List<Pair<String, Int>>>()
            val eo = o.getJSONObject("extras")
            for (k in eo.keys()) {
                val seq = eo.getJSONArray(k)
                ex[k] = (0 until seq.length()).map {
                    seq.getJSONArray(it).getString(0) to seq.getJSONArray(it).getInt(1)
                }
            }
            fun strs(key: String) = (0 until o.getJSONArray(key).length()).map { o.getJSONArray(key).getString(it) }
            val walk = strs("walk")
            // Gangprofil fehlt bei den Katzen: dann rollt die Figur gleichmaessig.
            val go = o.optJSONArray("gait")
            val gait = if (go != null && go.length() == walk.size) (0 until go.length()).map { go.getDouble(it) }
            else List(walk.size) { 1.0 }
            return CharacterDef(
                o.getString("label"), fur, walk, o.getInt("walk_ticks"), strs("sit"),
                o.getString("blink"), strs("sleep"), strs("jump"), strs("drag"), o.getString("hop"), ex,
                gait,
            )
        }
    }
}

object Sprites {
    const val KEY = "#ff00ff"

    private const val FUR_MAX_V = 0.13          // dunkle Figuren: alles bis hierhin ist Fell
    private const val PUPIL = '§'                // eigenes Zeichen fuer Pupillen/Augenrand
    private const val PUPIL_COLOR = "#121216"

    // ---------------------------------------------------------------- Farbrechnung (colorsys-Getreu)

    fun hexToArgb(hex: String): Int =
        (0xFF000000L or (hex.substring(1, 3).toLong(16) shl 16) or
                (hex.substring(3, 5).toLong(16) shl 8) or hex.substring(5, 7).toLong(16)).toInt()

    /** colorsys.rgb_to_hsv, wortgetreu: (h, s, v) mit h,s,v in [0,1]. */
    private fun hsv(color: String): DoubleArray {
        val r = color.substring(1, 3).toInt(16) / 255.0
        val g = color.substring(3, 5).toInt(16) / 255.0
        val b = color.substring(5, 7).toInt(16) / 255.0
        val maxc = maxOf(r, g, b)
        val minc = minOf(r, g, b)
        if (minc == maxc) return doubleArrayOf(0.0, 0.0, maxc)
        val s = (maxc - minc) / maxc
        val d = maxc - minc
        val rc = (maxc - r) / d
        val gc = (maxc - g) / d
        val bc = (maxc - b) / d
        var h = when {
            r == maxc -> bc - gc
            g == maxc -> 2.0 + rc - bc
            else -> 4.0 + gc - rc
        }
        h = h / 6.0
        h %= 1.0
        if (h < 0) h += 1.0
        return doubleArrayOf(h, s, maxc)
    }

    /** Farbe abdunkeln (f <= 1) oder Richtung Weiss aufhellen (f > 1); Python-rund = Math.rint. */
    private fun shade(color: String, f: Double): String {
        val r = color.substring(1, 3).toInt(16) / 255.0
        val g = color.substring(3, 5).toInt(16) / 255.0
        val b = color.substring(5, 7).toInt(16) / 255.0
        val rgb = if (f <= 1) {
            doubleArrayOf(r * f, g * f, b * f)
        } else {
            val k = minOf(1.0, f - 1)
            doubleArrayOf(r + (1 - r) * k, g + (1 - g) * k, b + (1 - b) * k)
        }
        return "#%02x%02x%02x".format(
            maxOf(0, minOf(255, Math.rint(rgb[0] * 255).toInt())),
            maxOf(0, minOf(255, Math.rint(rgb[1] * 255).toInt())),
            maxOf(0, minOf(255, Math.rint(rgb[2] * 255).toInt())),
        )
    }

    // ---------------------------------------------------------------- compose (Bild + Herz/Zzz)

    /** Einzelbild als Textzeilen (W x BODY_H+FX_H), optional gespiegelt und mit Herz/Zzz. */
    fun compose(look: Look, name: String, facingLeft: Boolean, fx: String? = null, fxPhase: Int = 0): List<String> {
        val w = look.W
        val h = look.h
        var rows = look.sprites.getValue(name).map { it.padEnd(w, '.').take(w) }
        rows = List(h - rows.size) { ".".repeat(w) } + rows
        if (facingLeft) rows = rows.map { it.reversed() }
        val grid = rows.map { it.toMutableList() }

        fun stamp(glyph: List<String>, col: Int, row: Int) {
            val gw = glyph[0].length
            var c = col
            if (facingLeft) c = w - c - gw
            for (dy in glyph.indices) {
                val line = glyph[dy]
                for (dx in line.indices) {
                    val ch = line[dx]
                    val y = row + dy
                    val x = c + dx
                    if (ch != '.' && y in 0 until h && x in 0 until w) grid[y][x] = ch
                }
            }
        }

        val head = look.head
        if (head != null) {  // Effekte ueber der Kopfmitte (vom Konverter ermittelt)
            val anchor = head.getValue(name)
            val hx = anchor[0]
            val top = anchor[1] + look.fxH
            when (fx) {
                "heart" -> {
                    val g = look.fx.getValue("heart")
                    stamp(g, hx - g[0].length / 2, maxOf(0, top - g.size - 1 + (fxPhase % 2)))
                }
                "zzz" -> {
                    val g = look.fx.getValue("z")
                    stamp(g, hx + 1, maxOf(0, top - g.size + 2 - (fxPhase % 3)))
                }
            }
        } else {
            val col = fxColumn(look, name)
            when (fx) {
                "heart" -> stamp(look.fx.getValue("heart"), col, if (fxPhase % 2 != 0) 0 else 1)
                "zzz" -> {
                    stamp(look.fx.getValue("z1"), col + 4, 14 - (fxPhase % 3))
                    if (fxPhase % 3 != 0) stamp(look.fx.getValue("z2"), col, 8 - 2 * (fxPhase % 3))
                }
            }
        }
        return grid.map { it.joinToString("") }
    }

    /** Feste Effekt-Spalte (Figuren ohne Kopf-Anker, z.B. die orange Katze). */
    private fun fxColumn(look: Look, name: String): Int {
        val cols = look.fxCol ?: return look.W / 2
        for (prefix in cols.keys.sortedByDescending { it.length }) {
            if (name.startsWith(prefix)) return cols.getValue(prefix)
        }
        return look.W / 2
    }

    /** Raster -> ARGB-Feld, ganzzahlig vergroessert; "." und Schluesselfarbe werden transparent. */
    fun gridToArgb(grid: List<String>, scale: Int, palette: Map<Char, String>): IntArray {
        val key = hexToArgb(KEY)
        val conv = HashMap<Char, Int>(palette.size + 1)
        conv['.'] = 0
        for ((c, hex) in palette) {
            val a = hexToArgb(hex)
            conv[c] = if (a == key) 0 else a
        }
        val w = grid[0].length * scale
        val out = IntArray(w * grid.size * scale)
        for ((gy, row) in grid.withIndex()) {
            for (dy in 0 until scale) {
                val base = (gy * scale + dy) * w
                for (x in 0 until w) out[base + x] = conv.getValue(row[x / scale])
            }
        }
        return out
    }

    // ---------------------------------------------------------------- Fellfarbe (recolor)

    private fun darkKeys(look: Look): Set<Char> =
        look.palette.filterValues { hsv(it)[2] <= FUR_MAX_V }.keys

    private fun pixels(look: Look): Sequence<Char> =
        look.sprites.values.asSequence().flatMap { it.asSequence() }.flatMap { it.asSequence() }.filter { it != '.' }

    /** Figur mit benannten Fellfarben oder ueberwiegend dunkle Figur. */
    fun canRecolor(ch: CharacterDef, looks: Map<String, Look>): Boolean {
        if (!ch.fur.isNullOrEmpty()) return true
        for (look in looks.values) {
            val dark = darkKeys(look)
            var n = 0
            var d = 0
            for (c in pixels(look)) {
                n++
                if (c in dark) d++
            }
            if (n == 0 || d.toDouble() / n <= 0.5) return false
        }
        return true
    }

    /**
     * Haufigste Farbe auf der Silhouettenkante, falls sie nicht zum Fell gehoert – der helle
     * Rand, den der Konverter fuer dunklen Untergrund setzt. Er wird zur dunklen Kontur.
     */
    private fun rim(look: Look, dark: Set<Char>): Char? {
        val counts = LinkedHashMap<Char, Int>()
        for (rows in look.sprites.values) {
            for (y in rows.indices) {
                val row = rows[y]
                for (x in row.indices) {
                    val c = row[x]
                    if (c == '.') continue
                    val at = fun(xx: Int, yy: Int): Char =
                        if (yy in rows.indices && xx in rows[yy].indices) rows[yy][xx] else '.'
                    if (at(x - 1, y) == '.' || at(x + 1, y) == '.' || at(x, y - 1) == '.' || at(x, y + 1) == '.') {
                        counts[c] = (counts[c] ?: 0) + 1
                    }
                }
            }
        }
        if (counts.isEmpty()) return null
        val total = counts.values.sum()
        var best: Char? = null
        var bestN = -1
        for ((c, n) in counts) if (n > bestN) { best = c; bestN = n }   // erstes Max wie Python max()
        val b = best!!
        return if (b !in dark && bestN * 2 > total) b else null
    }

    private fun isEye(color: String): Boolean {
        val (h, s, v) = hsv(color)
        return h * 360 in 30.0..200.0 && s > 0.5 && v > 0.3   // gelb bis gruen, kraeftig
    }

    /**
     * Dunkle Pixel mit mindestens zwei Augen-Nachbarn (8er-Nachbarschaft) bekommen das
     * PUPIL-Zeichen – sie gehoeren zu Pupille oder Augenrand und sollen dunkel bleiben.
     */
    private fun keepPupils(look: Look, dark: Set<Char>): Map<String, List<String>> {
        val eye = look.palette.filterValues { isEye(it) }.keys
        val out = LinkedHashMap<String, List<String>>()
        for ((name, rows) in look.sprites) {
            val new = rows.mapIndexed { y, row ->
                val line = row.toCharArray()
                for (x in row.indices) {
                    if (row[x] !in dark) continue
                    var n = 0
                    for (yy in y - 1..y + 1) for (xx in x - 1..x + 1) {
                        if (yy == y && xx == x) continue
                        if (yy in rows.indices && xx in rows[yy].indices && rows[yy][xx] in eye) n++
                    }
                    if (n >= 2) line[x] = PUPIL
                }
                String(line)
            }
            out[name] = new
        }
        return out
    }

    /**
     * Look mit Fellfarbe `color` ("#rrggbb"); ohne Farbe oder bei nicht umfaerbbarer Figur
     * unveraendert. Liefert eine Kopie, das Original bleibt. wie characters.recolor –
     * can_recolor prueft dabei alle Looks der Figur.
     */
    fun recolorLook(ch: CharacterDef, looks: Map<String, Look>, look: Look, color: String?): Look {
        if (color.isNullOrEmpty() || !canRecolor(ch, looks)) return look
        val pal = look.palette
        var newPal = LinkedHashMap<Char, String>(pal)
        var newSprites = look.sprites
        val fur = ch.fur
        if (!fur.isNullOrEmpty()) {
            val furKeys = fur.map { it[0] }     // fur nennt Paletten-Schluessel (ein Zeichen)
            val base = furKeys.firstOrNull { pal.containsKey(it) }
            val baseV = if (base != null) {
                hsv(pal.getValue(base))[2].let { if (it == 0.0) 1.0 else it }
            } else 1.0
            for (k in furKeys) {
                val old = pal[k] ?: continue
                newPal[k] = shade(color, hsv(old)[2] / baseV)
            }
        } else {
            val dark = darkKeys(look)
            for (k in dark) {
                newPal[k] = shade(color, 0.55 + 0.6 * hsv(pal.getValue(k))[2] / FUR_MAX_V)  // 55 %..115 %
            }
            rim(look, dark)?.let { newPal[it] = shade(color, 0.38) }
            newPal[PUPIL] = PUPIL_COLOR
            newSprites = keepPupils(look, dark)
        }
        return look.withPaletteAndSprites(newPal, newSprites)
    }
}
