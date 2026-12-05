import korlibs.korge.gradle.*

plugins {
	alias(libs.plugins.korge)
	`maven-publish`
}

// Explicit, so android-shell/ (a genuinely separate Gradle build, see settings.gradle.kts) can
// depend on this project's Android artifact deterministically via mavenLocal(), the same reason
// paywall-build/build.gradle.kts pins its own group/version.
group = "com.sample.demo"
version = "1.0"

korge {
	id = "com.sample.demo"
	name = "Infiltrate - Shadow Heist"
	icon = file("icon.png")

// To enable all targets at once

	//targetAll()

// To enable targets based on properties/environment variables
	//targetDefault()

// To selectively enable targets
	
	targetJvm()
	targetJs()
    targetWasm()
	targetDesktop()
	targetIos()
	targetAndroid()

	// Compose owns the real menu/UI on Android too now (android-shell/), same as iOS's
	// ios-shell/ - so KorGE must stop generating its own launcher MainActivity/manifest here
	// (which would otherwise conflict: two launcher activities, one showing gameplay directly
	// with no menu at all). See .junie/guidelines.md "Watch ad to continue" / android-shell.
	androidLibrary = true

	serializationJson()
}

(extensions.findByName("android") as? com.android.build.gradle.BaseExtension)?.apply {
    defaultConfig {
        minSdk = 23
    }
}



dependencies {
    add("commonMainApi", project(":deps"))
    //add("commonMainApi", project(":korge-dragonbones"))
}

tasks.withType<JavaExec>().configureEach {
    if (project.hasProperty("startLevel")) {
        // main.kt reads this via korlibs.io.lang.Environment["startLevel"], which is backed by
        // real OS environment variables (System.getenv), NOT JVM system properties - a plain
        // systemProperty(...) here (as this used to be) is invisible to it, so every launch
        // silently fell back to level_1 no matter which mission was actually picked.
        environment("startLevel", project.property("startLevel") as String)
    }
    if (project.hasProperty("windowSize")) {
        // Same environment-variable (not system-property) route as startLevel above, read by
        // main.kt's own `windowSize`. It lets a desktop run stand in for a device aspect ratio
        // that cannot be tested on this machine: -PwindowSize=1024x768 is an iPad, 932x400 a
        // 21:9 phone. See game.model.ScreenLayout.
        environment("windowSize", project.property("windowSize") as String)
    }
    if (project.hasProperty("hideUi")) {
        // main.kt reads this once at startup (Environment["hideUi"] == "true") and sets
        // GameplayScene.debugHideAllUi before the scene is even created, so the UI starts hidden
        // from the first frame - unlike a runtime F3 keypress, which can be missed if it arrives
        // before the scene has finished loading.
        environment("hideUi", project.property("hideUi") as String)
    }
}

tasks.withType<Test>().configureEach {
    maxHeapSize = "2g"
    // No game music or sound out of the speakers while tests run - see GameAudio.silentForTesting.
    environment("INFILTRATE_SILENT_AUDIO", "1")
}
