import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// Signatur liegt nicht im Repository: eine keystore.properties (in .gitignore) nennt
// storeFile/storePassword/keyAlias/keyPassword. Fehlt die Datei, entsteht der
// Release-Bau unteschrieben – fur Play App Signing ist das ohnehin der Upload-Key.
val keystoreProps = Properties().apply {
    val f = rootProject.file("keystore.properties")
    if (f.exists()) f.inputStream().use { load(it) }
}

android {
    namespace = "org.eu.pikasso.miezi"
    compileSdk = 36

    defaultConfig {
        applicationId = "org.eu.pikasso.miezi"
        minSdk = 28          // Android 9 - wie ANeko Reborn, deckt ~alle tauglichen Geraete ab
        targetSdk = 36
        versionCode = 2
        versionName = "1.3.1"        // Hasen-Posen nachgearbeitet, Meldungs-/Akku-Tipps fuehren hin; an Desktop-Tag v1.3.1 angeglichen
    }

    signingConfigs {
        if (keystoreProps.isNotEmpty()) {
            create("release") {
                storeFile = rootProject.file(keystoreProps.getProperty("storeFile"))
                storePassword = keystoreProps.getProperty("storePassword")
                keyAlias = keystoreProps.getProperty("keyAlias")
                keyPassword = keystoreProps.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            // Der Code kennt keine Reflexion und keine dynamischen Namen: R8 kann
            // ohne Keep-Regeln ans Werk, Ressourcen schaeren obendrauf (A.3-8).
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.findByName("release")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

// bewusst leer: das Geruest kommt mit dem Framework aus (kein AndroidX/Compose)
dependencies {
    // M1-Paritaetstest laeuft als reine JVM-Unit-Test: junit + kotlin-test, und
    // das echte org.json (im android.jar stecken nur Stub-Klassen, die "Stub!" werfen).
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.jetbrains.kotlin:kotlin-test-junit:2.1.20")
    testImplementation("org.json:json:20240303")
}
