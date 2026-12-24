package org.eu.pikasso.miezi

import java.io.ByteArrayOutputStream
import java.io.File
import java.util.zip.Inflater

/**
 * Winziger PNG-Leser fuer die Golden-Dateien – bewusst ohne javax.imageio:
 * Unit-Tests kompilieren gegen android.jar, und das kennt ImageIO nicht.
 * Kann genau das, was tools/gen_android_golden.py schreibt: 8-Bit-RGBA,
 * Filter 0 (None), IDAT als zlib-Strom.
 */
object Png {

    /** Liefert (Breite, Hoehe, ARGB-Pixel zeilenweise). */
    fun readRgba(path: File): Triple<Int, Int, IntArray> {
        val b = path.readBytes()
        require(b[1] == 'P'.code.toByte() && b[2] == 'N'.code.toByte() && b[3] == 'G'.code.toByte()) {
            "kein PNG: $path"
        }
        var pos = 8
        var w = 0
        var h = 0
        var bitDepth = -1
        var colorType = -1
        val idat = ByteArrayOutputStream()
        while (pos < b.size) {
            val len = readInt(b, pos)
            val type = String(b, pos + 4, 4, Charsets.ISO_8859_1)
            val data = pos + 8
            when (type) {
                "IHDR" -> {
                    w = readInt(b, data); h = readInt(b, data + 4)
                    bitDepth = b[data + 8].toInt() and 0xFF
                    colorType = b[data + 9].toInt() and 0xFF
                }
                "IDAT" -> idat.write(b, data, len)
                "IEND" -> { /* ende */ }
            }
            pos += 12 + len  // Laenge + Typ + Daten + CRC
        }
        require(bitDepth == 8 && colorType == 6) { "erwartet 8-Bit-RGBA, ist $bitDepth/$colorType" }
        val raw = inflate(idat.toByteArray())
        val stride = w * 4
        val px = IntArray(w * h)
        var rp = 0
        for (y in 0 until h) {
            val filter = raw[rp].toInt() and 0xFF
            require(filter == 0) { "Golden-PNGs nutzen nur Filter 0, Zeile $y hat $filter" }
            rp++
            for (x in 0 until w) {
                val r = raw[rp + x * 4].toInt() and 0xFF
                val g = raw[rp + x * 4 + 1].toInt() and 0xFF
                val bl = raw[rp + x * 4 + 2].toInt() and 0xFF
                val a = raw[rp + x * 4 + 3].toInt() and 0xFF
                px[y * w + x] = (a shl 24) or (r shl 16) or (g shl 8) or bl
            }
            rp += stride
        }
        return Triple(w, h, px)
    }

    private fun inflate(data: ByteArray): ByteArray {
        val inf = Inflater()
        inf.setInput(data)
        val out = ByteArrayOutputStream(data.size * 4)
        val buf = ByteArray(64 * 1024)
        while (!inf.finished()) {
            val n = inf.inflate(buf)
            if (n == 0 && inf.needsInput()) break
            out.write(buf, 0, n)
        }
        inf.end()
        return out.toByteArray()
    }

    private fun readInt(b: ByteArray, p: Int): Int =
        (b[p].toInt() and 255) shl 24 or (b[p + 1].toInt() and 255) shl 16 or
                (b[p + 2].toInt() and 255) shl 8 or (b[p + 3].toInt() and 255)
}
