package org.eu.pikasso.miezi

import org.json.JSONObject
import java.io.File
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotEquals
import kotlin.test.assertTrue

/**
 * M1-Paritaetstest: der Kotlin-Renderer (Sprites.kt) muss die Golden-PNGs aus
 * tools/gen_android_golden.py auf den Pixel genau treffen. Die PNGs stammen
 * von characters.compose + der Pixelsemantik von grid_to_photo – identische
 * Quelle also, die die Desktop-Miezis zeichnen.
 *
 * Laeuft als reine JVM-Unit-Test (testDebugUnitTest): keine Robolectric, kein
 * Geraet – Sprites.kt ist bewusst frei von Android-Klassen.
 */
class SpritesGoldenTest {

    private class Assets(val ch: CharacterDef, val looks: Map<String, Look>, val manifest: JSONObject)

    private fun load(id: String): Assets {
        val o = JSONObject(File("src/main/assets/sprites/$id.json").readText())
        return Assets(CharacterDef.parse(o.getJSONObject("character")),
                      Look.parseLooks(o.getJSONObject("looks")), o)
    }

    private data class Pose(val name: String, val facingLeft: Boolean, val fx: String?, val phase: Int)

    /** Dieselbe Posen-Ableitung wie tools/gen_android_golden.py / preview() in miezi_linux.py. */
    private fun poses(ch: CharacterDef): List<Pose> {
        val shots = (ch.walk + ch.walk).take(4).map { Pose(it, false, null, 0) }.toMutableList()
        shots += Pose(ch.sit[0], false, "heart", 1)
        shots += Pose(ch.blink, false, null, 0)
        shots += Pose(ch.sleep[0], false, "zzz", 1)
        shots += Pose(ch.sleep[1.coerceAtMost(ch.sleep.lastIndex)], true, "zzz", 2)
        shots += Pose(ch.jump.last(), true, "heart", 1)
        for ((_, seq) in ch.extras.toSortedMap()) {
            shots += seq.map { it.first }.toSortedSet().map { Pose(it, false, null, 0) }
        }
        return shots
    }

    /** Alle Posen nebeneinander (Luecke 2*scale px, transparent) – exakt wie der Python-Generator. */
    private fun renderStrip(a: Assets, scale: Int, color: String?): Triple<Int, Int, IntArray> {
        val look = Sprites.recolorLook(a.ch, a.looks, a.looks.getValue("std"), color)
        val shots = poses(a.ch)
        val cw = look.W * scale
        val chh = look.h * scale
        val gap = 2 * scale
        val width = shots.size * cw + (shots.size - 1) * gap
        val px = IntArray(width * chh)
        var x0 = 0
        for (p in shots) {
            val grid = Sprites.compose(look, p.name, p.facingLeft, p.fx, p.phase)
            val cell = Sprites.gridToArgb(grid, scale, look.palette)
            for (y in 0 until chh) {
                System.arraycopy(cell, y * cw, px, y * width + x0, cw)
            }
            x0 += cw + gap
        }
        return Triple(width, chh, px)
    }

    private fun assertGolden(name: String, a: Assets, scale: Int, color: String?) {
        val (w, h, px) = renderStrip(a, scale, color)
        val (rw, rh, ref) = Png.readRgba(File("src/test/resources/golden/$name.png"))
        assertEquals(w, rw, "$name: Breite")
        assertEquals(h, rh, "$name: Hoehe")
        var diff = 0
        var first = -1
        for (i in px.indices) {
            if (px[i] != ref[i]) {
                diff++
                if (first < 0) first = i
            }
        }
        assertEquals(0, diff, "$name: $diff Pixel unterschiedlich, erstes bei (${first % w}|${first / w})")
    }

    @Test fun schwarzPosen() = assertGolden("schwarz_poses", load("schwarz"), 1, null)
    @Test fun schwarzSkaliert2x() = assertGolden("schwarz_scale2", load("schwarz"), 2, null)
    @Test fun schwarzGrau() = assertGolden("schwarz_grau", load("schwarz"), 1, "#8c8c94")
    @Test fun orangePosen() = assertGolden("orange_poses", load("orange"), 1, null)
    @Test fun eselPosen() = assertGolden("esel_poses", load("esel"), 1, null)
    @Test fun eselGrau() = assertGolden("esel_grau", load("esel"), 1, "#8c8c94")

    // ------------------------------------------------------------------ Detail-Tests

    @Test fun spiegelnIstExakteSpiegelung() {
        // Nur der Koerper wird gespiegelt – Herz/Zzz stempelt Python ungespiegelt
        // (nur die Position wird gespiegelt), also ohne Effekt testen.
        val a = load("schwarz")
        val look = a.looks.getValue("std")
        for (name in listOf("walk1", "walk3", "sit2", "sleep1")) {
            val right = Sprites.compose(look, name, false)
            val left = Sprites.compose(look, name, true)
            assertEquals(right.map { it.reversed() }, left, "$name: Spiegelbild falsch")
        }
    }

    @Test fun umfaerbenErhaeltAugenUndKern() {
        val a = load("schwarz")
        val look = a.looks.getValue("std")
        val grau = Sprites.recolorLook(a.ch, a.looks, look, "#8c8c94")
        assertEquals("#e8c529", grau.palette[';'], "Augengelb darf nicht mitwandern")
        assertNotEquals(look.palette['a'], grau.palette['a'], "Fell muss sich aendern")
        assertEquals("#121216", grau.palette['§'], "Pupillen-Zeichen muss dunkle Farbe bekommen")
        assertTrue(grau.sprites.getValue("sit1").any { it.contains('§') },
                   "Pupillen nahe dem Auge muessten zu § geworden sein")
    }

    @Test fun canRecolorEntsprichtManifest() {
        for (id in listOf("schwarz", "orange", "esel")) {
            val a = load(id)
            assertEquals(a.manifest.getBoolean("can_recolor"), Sprites.canRecolor(a.ch, a.looks),
                         "$id: Manifest sagt was anderes als die Rechnung")
        }
    }

    @Test fun schluesselfarbeWirdTransparent() {
        // synthetische Palette: ein Zeichen in Schluesselfarbe, eines normal
        val palette = mapOf('x' to "#ff00ff", 'o' to "#e8c529")
        val px = Sprites.gridToArgb(listOf("xo"), 1, palette)
        assertEquals(0, px[0], "Pixel in Schluesselfarbe muss transparent werden")
        assertEquals(Sprites.hexToArgb("#e8c529"), px[1], "normale Farbe bleibt opaque")
        val px2 = Sprites.gridToArgb(listOf(".."), 1, palette)
        assertEquals(0, px2[0], "und '.' sowieso")
    }
}
