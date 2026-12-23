// Miezi für Android –wurzelprojekt. Versionen bewusst konservativ gewählt:
// AGP 8.9.3 unterstuetzt compileSdk 36, Gradle 8.11.1 und Kotlin 2.1.20 sind
// deren freigegebene Partner. Android Studio darf beim Oeffen gern Upgrades
// vorschlagen – es oeffnet das Projekt auch so.
plugins {
    id("com.android.application") version "8.9.3" apply false
    id("org.jetbrains.kotlin.android") version "2.1.20" apply false
}
