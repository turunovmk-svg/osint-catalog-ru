plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

val webAssetsDir = layout.buildDirectory.dir("generated/webAssets")
val copyWebAppAssets by tasks.registering(Copy::class) {
    from(rootProject.projectDir) {
        include("index.html", "app.js", "styles.css", "manifest.webmanifest", "service-worker.js")
        include("data/**")
        include("icons/**")
    }
    into(webAssetsDir.map { it.dir("www") })
}

android {
    namespace = "ru.osintcatalog.catalog"
    compileSdk = 35

    defaultConfig {
        applicationId = "ru.osintcatalog.catalog"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "1.0.0"
    }

    sourceSets["main"].assets.srcDir(webAssetsDir)
    tasks.named("preBuild").configure { dependsOn(copyWebAppAssets) }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.webkit:webkit:1.12.1")
}
