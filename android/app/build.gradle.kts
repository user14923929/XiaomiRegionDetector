plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "org.user14923929.xrd"
    compileSdk = 34

    defaultConfig {
        applicationId = "org.user14923929.xrd"
        minSdk = 21
        targetSdk = 34
        // CI passes -PxrdVersion=<tag without "v">; local builds use the default.
        val xrdVersion = (project.findProperty("xrdVersion") as String?) ?: "1.1.0"
        val parts = xrdVersion.split(".").map { it.toIntOrNull() ?: 0 } + listOf(0, 0, 0)
        versionName = xrdVersion
        versionCode = parts[0] * 10000 + parts[1] * 100 + parts[2]
    }

    // Release signing is optional and configured via environment variables (used by CI).
    val keystorePath: String? = System.getenv("XRD_KEYSTORE")
    if (keystorePath != null) {
        signingConfigs {
            create("release") {
                storeFile = file(keystorePath)
                storePassword = System.getenv("XRD_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("XRD_KEY_ALIAS")
                keyPassword = System.getenv("XRD_KEY_PASSWORD")
            }
        }
    }

    buildTypes {
        release {
            signingConfig = signingConfigs.findByName("release")
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"))
        }
    }

    // Shared region database: ../../core/regions.json is bundled as an asset.
    sourceSets["main"].assets.srcDir("../../core")

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_1_8
        targetCompatibility = JavaVersion.VERSION_1_8
    }
    kotlinOptions { jvmTarget = "1.8" }
}

dependencies {
    // No runtime dependencies on purpose.
    testImplementation("junit:junit:4.13.2")
}
