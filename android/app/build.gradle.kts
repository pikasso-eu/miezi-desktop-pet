plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "eu.pikasso.miezi"
    compileSdk = 36

    defaultConfig {
        applicationId = "eu.pikasso.miezi"
        minSdk = 28          // Android 9 - wie ANeko Reborn, deckt ~alle tauglichen Geraete ab
        targetSdk = 36
        versionCode = 1
        versionName = "0.1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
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
