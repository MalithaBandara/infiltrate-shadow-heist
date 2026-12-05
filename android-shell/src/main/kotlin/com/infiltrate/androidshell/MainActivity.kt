package com.infiltrate.androidshell

import android.os.Build
import android.os.Bundle
import android.os.Debug
import android.util.Log
import android.os.LocaleList
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.EnterTransition
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeOut
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.lifecycle.lifecycleScope
import app.lexilabs.basic.ads.BasicAds
import app.lexilabs.basic.ads.DependsOnGoogleMobileAds
import app.lexilabs.basic.ads.RequestConfiguration
import com.infiltrate.ads.AdConsent
import com.infiltrate.ads.AdPrivacy
import com.infiltrate.ads.ContinueAdContent
import com.infiltrate.ads.ContinueAdTrigger
import com.infiltrate.ads.InterstitialAdContent
import com.infiltrate.ads.InterstitialAdTrigger
import com.infiltrate.billing.StoreBilling
import com.infiltrate.review.InAppReview
import com.infiltrate.storage.PlatformStorage
import com.infiltrate.ui.NavigationRoot
import com.sample.demo.ads.AndroidContinueAdBridgeState
import com.sample.demo.audio.AndroidGameSfxOutputState
import com.sample.demo.lifecycle.GameAppLifecycle
import com.sample.demo.nav.AndroidLevelExitBridgeState
import com.sample.demo.review.AndroidInAppReviewBridgeState
import game.model.DeviceScreen
import game.model.GameProfileStorage
import game.model.LevelData
import game.model.LoadingScreenSignal
import game.model.MapBackedGameProfileStorage
import game.model.SystemLanguage
import game.scene.DeviceViewport
import game.scene.GameAudio
import game.scene.GamePreload
import game.scene.GameplayScene
import korlibs.image.color.Colors
import korlibs.io.android.AndroidCoroutineContext
import korlibs.io.async.launchImmediately
// KorgeConfig, not Korge: Korge.kt defines both a `data class Korge(...)` (what loadModule
// actually needs) AND several top-level `suspend fun Korge(...)` overloads sharing the exact
// same name, including one that also accepts a `main` parameter - so even a fully-named `Korge(
// main = {...})` call still resolves ambiguously to either. `KorgeConfig` is Korge.kt's own
// typealias for just the data class, with no such overload to collide with.
import korlibs.korge.KorgeConfig
import korlibs.korge.android.KorgeAndroidView
import korlibs.korge.scene.SceneContainer
import korlibs.korge.scene.sceneContainer
import korlibs.math.geom.Size
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlin.math.abs

// Duplicated from src/main.kt (the desktop/JVM entry point), not imported: main.kt has no
// package declaration, and Kotlin cannot import unnamed-package symbols from a file that does
// have one. Keep this in sync with main.kt if it ever changes.
//
// This is only the size hint KorGE starts from. The canvas it actually draws into comes from
// DeviceScreen.viewport (game.model.ScreenLayout), which is derived from this device's real
// screen below in publishScreenMetrics() - a fixed 1040x480 was letterboxed on every phone that
// isn't the reference Galaxy S25 Ultra, and lost 38% of the screen to black bars on a 4:3 iPad.
private val windowSize = Size(1560, 720)

/** The display refresh asked for while gameplay is showing - see MainActivity.applyGameplayFrameRate. */
private const val GAMEPLAY_REFRESH_HZ = 60f

/** The longest the loading cover stays up waiting for KorGE's loading screen - see LoadingCover. */
private const val LOADING_COVER_TIMEOUT_MS = 20_000L

/** How long the cover stays after KorGE says its loading screen is drawn, for that frame to reach the display. */
private const val LOADING_COVER_HOLD_MS = 150L

/** How long the loading cover takes to fade off KorGE's own loading screen. */
private const val LOADING_COVER_FADE_MS = 150

/** The intent action Firebase Test Lab launches a game loop test with - see MainActivity.runTestLoop. */
private const val TEST_LOOP_ACTION = "com.google.intent.action.TEST_LOOP"
private const val TEST_LOOP_TAG = "InfiltrateTestLoop"

/** How long a transition waits for a ready ad to reach the screen. Not a limit on the ad itself. */
private const val INTERSTITIAL_DISPLAY_TIMEOUT_MS = 10_000L

/**
 * Real Android host - the Android equivalent of ios-shell/Sources/AppDelegate.swift. Single
 * Activity, Compose (paywall-build's NavigationRoot) owns the menu, an embedded KorgeAndroidView
 * owns gameplay; both stay alive the whole time - matching the "Android Warm Engine Symmetry"
 * candidate architecture in .junie/guidelines.md and the already-proven-on-iOS "never destroy the
 * warm engine" pattern from the switch-spike.
 *
 * RESOLVED (was UNVERIFIED): an earlier version toggled the KorgeAndroidView's own
 * `View.visibility` between VISIBLE and GONE to show/hide it behind the Compose menu. Confirmed
 * on a real device this does NOT just pause rendering the way the iOS switch-spike's
 * `window.rootViewController` swap does - going GONE tears down the GLSurfaceView-backed render
 * surface, and coming back to VISIBLE does not reliably bring it back: symptom was gameplay
 * staying a blank grey screen after returning from the "watch ad to continue" flow, since the
 * scene's own update loop (which is what notices a granted continue and restarts the level -
 * GameplayScene.kt's addUpdater) never got to run again either. Fixed by never hiding the view at
 * all: it stays permanently attached/rendering, and the Compose menu is layered opaquely on top
 * of it instead. Trade-off, not yet measured: KorGE's render loop keeps ticking while covered by
 * the menu, unlike the iOS side where hiding via rootViewController swap was measured to
 * genuinely stop frames - so this may cost more battery while the menu is showing. Correctness
 * over that unmeasured cost was the right call here since the GONE path was observably broken.
 */
class MainActivity : ComponentActivity() {
    private var korgeView: KorgeAndroidView? = null
    private val showingGameplay = mutableStateOf(false)
    /** The loading cover is over KorGE's view: from a level start until KorGE's loading screen is up - see LoadingCover. */
    private val showingLoadingCover = mutableStateOf(false)
    /** The language the cover's label is in: the profile's, read when a level is started. */
    private val coverLanguage = mutableStateOf("en")
    private var activeSceneContainer: SceneContainer? = null
    private val profileStorage: GameProfileStorage by lazy {
        MapBackedGameProfileStorage(
            getRaw = { PlatformStorage.getRaw(it) },
            setRaw = { k, v -> PlatformStorage.setRaw(k, v) }
        )
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        PlatformStorage.init(this)
        // Before any profile storage is created: a first launch picks the device language if
        // the game is translated into it (see SystemLanguage / MapBackedGameProfileStorage).
        SystemLanguage.preferredTags = { LocaleList.getDefault().toLanguageTags().split(',') }
        publishScreenMetrics()
        observeSafeAreaInsets()
        // applicationContext, not this Activity - AndroidGameSfxOutputState is a long-lived
        // singleton (see GameSfxOutput's own doc comment), and this Activity is never recreated
        // in practice (single-Activity app, KorGE view never torn down), but there is no reason
        // for a static holder to pin an Activity when the application Context does everything
        // SoundPool's asset loading needs.
        AndroidGameSfxOutputState.context = applicationContext
        // The level music, decoded on a background thread while the menu is up instead of inside
        // the first level's load on KorGE's thread (10s of frozen loading screen on a Galaxy A52).
        AndroidGameSfxOutputState.prewarmMusic(GameAudio.MUSIC_FILE)
        // The player's atlas, the fonts and every level's shared art, decoded on a background
        // thread while the menu is up, so the first level's loading screen has only that level's
        // own art left to load - see GamePreload. Its resourcesVfs reads need the Context from the
        // coroutine (the KorGE view's own coroutines carry it; this one would not otherwise).
        GamePreload.start(AndroidCoroutineContext(applicationContext))
        // The loading cover's own copies of the loading screen's art, decoded in the background too.
        LoadingCoverArt.load(this)
        // GameplayScene raises this on KorGE's thread once its loading screen has been drawn. Drawn
        // is not yet displayed: the frame still has to be swapped and composited, a few frames on
        // (a recording showed the cover fading onto the empty view for three frames without this
        // hold), so the cover stays a moment longer before it starts to fade.
        LoadingScreenSignal.onShown = {
            runOnUiThread {
                window.decorView.postDelayed({ showingLoadingCover.value = false }, LOADING_COVER_HOLD_MS)
            }
        }
        StoreBilling.setApplication(application)
        StoreBilling.initialize(BuildConfig.REVENUECAT_GOOGLE_KEY)
        InAppReview.init(this)
        hideSystemBars()

        AndroidInAppReviewBridgeState.onReviewRequested = {
            runOnUiThread { InAppReview.requestReview() }
        }

        // GameplayScene's update loop runs on KorGE's own GL thread, not the UI thread - hop
        // back before touching Compose state (ContinueAdTrigger's MutableState, showingGameplay).
        AndroidContinueAdBridgeState.onContinueAdRequested = {
            runOnUiThread { showContinueAd() }
        }

        // QUIT / RETURN TO MENU / MAIN MENU / ALL CLEAR in GameplayScene.kt all call this.
        // Previously nothing was wired up at all - those buttons wrote to a storage key nothing
        // ever read, so the game just silently stayed on the KorGE view. Since the KorGE view is
        // never hidden (see the class doc comment), showing the menu again is exactly this one
        // flag flip - no surface teardown/recreation involved.
        AndroidLevelExitBridgeState.onReturnToMenuRequested = {
            runOnUiThread {
                showingGameplay.value = false
                maybeShowLevelExitInterstitial()
            }
        }

        // NEXT MISSION / RETRY / RESTART in GameplayScene.kt, which waits for finishTransitionAd()
        // before play starts again. Same GL-thread-to-UI-thread hop as above.
        AndroidLevelExitBridgeState.onTransitionAdRequested = {
            runOnUiThread { showTransitionInterstitial() }
        }

        // Google's consent message (GDPR) before the first ad request - see AdPrivacy. Nothing below
        // starts the ads SDK until this reports. Never on a Test Lab run: real ads on Google's test
        // phones would count as invalid traffic, and without consent no ad is ever requested.
        if (!isTestLoop) AdConsent.gather(this)

        setContent {
            // Google Mobile Ads SDK requires this before any ad request will succeed - matches
            // where AdMobVerifyContent() calls it once on iOS. Held back until the consent flow
            // settles (the ad hosts below hold back their own loads the same way).
            if (AdPrivacy.canRequestAds) {
                @OptIn(DependsOnGoogleMobileAds::class)
                BasicAds.Initialize()
                // Personalized ads - see AdMobVerifyScreen.kt for why DEFAULT rather than ENABLED.
                // A user who declined in Google's consent message, or opted out of ad
                // personalization in Android's own settings, is honoured by the SDK itself.
                @OptIn(DependsOnGoogleMobileAds::class)
                BasicAds.configuration = RequestConfiguration(
                    maxAdContentRating = null,
                    publisherPrivacyPersonalizationState = RequestConfiguration.PublisherPrivacyPersonalizationState.DEFAULT,
                    tagForChildDirectedTreatment = RequestConfiguration.TAG_FOR_CHILD_DIRECTED_TREATMENT_UNSPECIFIED,
                    tagForUnderAgeOfConsent = RequestConfiguration.TAG_FOR_UNDER_AGE_OF_CONSENT_UNSPECIFIED,
                    testDeviceIds = null,
                )
            }

            val gameplayVisible by showingGameplay
            // The one place every switch between menu and gameplay passes through.
            LaunchedEffect(gameplayVisible) { applyGameplayFrameRate(gameplayVisible) }
            val loadingCoverVisible by showingLoadingCover
            // A level that never reaches its loading screen must not leave the cover up for good.
            LaunchedEffect(loadingCoverVisible) {
                if (loadingCoverVisible) {
                    delay(LOADING_COVER_TIMEOUT_MS)
                    showingLoadingCover.value = false
                }
            }
            Box(Modifier.fillMaxSize()) {
                // Always attached and rendering - see the class doc comment above for why this
                // is never set to View.GONE. The Compose menu below draws opaquely over it
                // instead of it being hidden.
                AndroidView(
                    modifier = Modifier.fillMaxSize(),
                    factory = { ctx -> KorgeAndroidView(ctx).also { korgeView = it } }
                )
                if (!gameplayVisible) {
                    NavigationRoot(onStartLevel = { levelId -> startLevel(levelId) })
                }
                // Up in the same frame the menu goes, so KorGE's empty view is never what shows;
                // faded out over a few frames once the real loading screen is underneath it, so the
                // two renderers' sub-pixel differences are never swapped in one frame.
                AnimatedVisibility(
                    visible = gameplayVisible && loadingCoverVisible,
                    enter = EnterTransition.None,
                    exit = fadeOut(tween(LOADING_COVER_FADE_MS))
                ) {
                    LoadingCover(language = coverLanguage.value)
                }
                // Inert until Swift-equivalent (showContinueAd, below) sets
                // ContinueAdTrigger.requestShow() - see paywall-build/src/androidMain/kotlin/ContinueAdBridge.android.kt.
                ContinueAdContent()
                // Inert until maybeShowLevelExitInterstitial() below sets InterstitialAdTrigger.requestShow().
                InterstitialAdContent()
            }
        }
        if (isTestLoop) runTestLoop()
    }

    /** Launched by a Firebase Test Lab game loop test (debug builds only - see src/debug/AndroidManifest.xml). */
    private val isTestLoop: Boolean
        get() = BuildConfig.DEBUG && intent?.action == TEST_LOOP_ACTION

    /**
     * A Test Lab game loop: sits on the menu as a player would, starts a level, and logs memory
     * every 10s for a minute, so the run's logcat shows how far the load got and what killed it.
     * Scenario 1 (the default) is level 7, scenario 2 is level 1 as a control.
     */
    private fun runTestLoop() {
        val scenario = intent.getIntExtra("scenario", 1)
        val levelId = if (scenario == 2) "level_1" else "level_7"
        lifecycleScope.launch {
            delay(8_000)
            logTestLoopMemory("scenario $scenario: menu, starting $levelId")
            startLevel(levelId)
            for (second in 5..60 step 5) {
                delay(5_000)
                logTestLoopMemory("scenario $scenario: $levelId t+${second}s")
            }
            Log.i(TEST_LOOP_TAG, "scenario $scenario: $levelId still running after 60s - finishing")
            finish()
        }
    }

    private fun logTestLoopMemory(label: String) {
        val info = Debug.MemoryInfo()
        Debug.getMemoryInfo(info)
        val runtime = Runtime.getRuntime()
        val system = android.app.ActivityManager.MemoryInfo()
        (getSystemService(ACTIVITY_SERVICE) as android.app.ActivityManager).getMemoryInfo(system)
        Log.i(
            TEST_LOOP_TAG,
            "$label | pss=${info.totalPss / 1024}MB java=${(runtime.totalMemory() - runtime.freeMemory()) shr 20}MB" +
                "/${runtime.maxMemory() shr 20}MB native=${Debug.getNativeHeapAllocatedSize() shr 20}MB" +
                " graphics=${info.getMemoryStat("summary.graphics")}KB" +
                " deviceAvail=${system.availMem shr 20}MB/${system.totalMem shr 20}MB low=${system.lowMemory}"
        )
    }

    // Called every time GameplayScene.kt leaves gameplay back to the menu (QUIT / RETURN TO MENU /
    // MAIN MENU / ALL CLEAR, all via LevelExitBridge). Gated by InterstitialAdLimiter so this is a
    // rare event, not a call attached to every menu return - see .junie/guidelines.md.
    private fun maybeShowLevelExitInterstitial(): Boolean {
        val profile = profileStorage.getProfile()
        return InterstitialAdTrigger.maybeRequestShow(profile.totalLevelsCompleted, profile.isPremium)
    }

    // NEXT MISSION / RETRY / RESTART: same gate and same ad as the menu return. Always ends in
    // finishTransitionAd(), which is what releases GameplayScene. Finished only once the ad's
    // own Activity has gone (onDismissed), for the grey-screen reason in ContinueAdBridge.android.kt.
    private fun showTransitionInterstitial() {
        if (!maybeShowLevelExitInterstitial()) {
            AndroidLevelExitBridgeState.finishTransitionAd()
            return
        }
        lifecycleScope.launch {
            val displayDeadlineMs = System.currentTimeMillis() + INTERSTITIAL_DISPLAY_TIMEOUT_MS
            while (InterstitialAdTrigger.isAdFlowActive) {
                if (System.currentTimeMillis() >= displayDeadlineMs) InterstitialAdTrigger.cancelIfNotDisplayed()
                delay(100)
            }
            AndroidLevelExitBridgeState.finishTransitionAd()
        }
    }

    private fun startLevel(levelId: String) {
        val view = korgeView ?: return
        val levelData = LevelData.DEFAULT_LEVELS.firstOrNull { it.id == levelId } ?: LevelData.DEFAULT_LEVEL_1
        coverLanguage.value = profileStorage.getProfile().language
        showingLoadingCover.value = true
        showingGameplay.value = true
        if (view.moduleLoaded) {
            val sc = activeSceneContainer
            if (sc != null) {
                sc.stage?.launchImmediately {
                    // Re-assert the device canvas before building the scene: the module is loaded
                    // once and re-targeted for every later level, so this is what picks up a
                    // window that changed shape since (a foldable opening, or Android 16 ignoring
                    // the orientation lock on a large screen).
                    DeviceViewport.apply(sc.views, sc)
                    sc.changeTo { GameplayScene(levelData) }
                }
                return
            }
        }
        val viewport = DeviceScreen.viewport
        lifecycleScope.launch {
            view.loadModule(
                KorgeConfig(
                    windowSize = windowSize,
                    // This device's canvas, not a fixed 1040x480 - see game.model.ScreenLayout.
                    virtualSize = Size(viewport.width, viewport.height),
                    // displayMode's own default (KorgeDisplayMode.DEFAULT = CENTER) is already
                    // ScaleMode.SHOW_ALL + Anchor.CENTER + clipBorders=true, matching main.kt's
                    // explicit scaleMode = ScaleMode.SHOW_ALL - that parameter name only exists
                    // on Korge.kt's deprecated suspend-function overload, not the data class.
                    backgroundColor = Colors["#16161d"],
                    title = "Infiltrate: Shadow Heist",
                    main = {
                        val sc = sceneContainer()
                        activeSceneContainer = sc
                        DeviceViewport.apply(views, sc)
                        sc.changeTo { GameplayScene(levelData) }
                    }
                )
            )
        }
    }

    private fun showContinueAd() {
        // Deliberately does not touch showingGameplay: gameplay is never hidden (see the class
        // doc comment), and ContinueAdContent() is composed unconditionally below, so the ad can
        // load in the background and its own full-screen Activity will cover whatever's on
        // screen once it's ready. Flipping to the main menu here used to be what the player saw
        // for the few seconds the ad spent loading, before it appeared.
        ContinueAdTrigger.requestShow()
        lifecycleScope.launch {
            val deadlineMs = System.currentTimeMillis() + 30_000
            while (System.currentTimeMillis() < deadlineMs) {
                if (ContinueAdTrigger.consumeOutcomeFinished()) {
                    if (ContinueAdTrigger.rewardEarned) {
                        AndroidContinueAdBridgeState.grantContinue()
                    }
                    break
                }
                delay(100)
            }
        }
    }

    // Immersive fullscreen - a swipe from the edge can still reveal the system bars transiently
    // (BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE), but they auto-hide again rather than staying
    // shown, and onWindowFocusChanged re-applies this after any such reveal or app-switch return.
    private fun hideSystemBars() {
        WindowCompat.setDecorFitsSystemWindows(window, false)
        WindowInsetsControllerCompat(window, window.decorView).let { controller ->
            controller.hide(WindowInsetsCompat.Type.systemBars())
            controller.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        }
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) hideSystemBars()
    }

    /**
     * Gameplay at 60Hz; the menu at whatever the system picks.
     *
     * KorGE's view is a continuously rendering GLSurfaceView, so it draws once per display refresh
     * - 120 times a second on a 120Hz panel, twice the work of 60 for the same game (the world is
     * dt-based and Player sub-steps at 1/60, so nothing plays differently; every simulation test
     * already runs at 1/60). KorGE has no frame cap of its own on Android (GameWindow.fps is
     * ignored there, and Views.forceRenderEveryFrame = false makes it worse - see
     * .junie/guidelines.md "Device heating"), so the lever is the display itself: while gameplay is
     * showing, the window asks for the 60Hz mode at the CURRENT resolution, and lets it go again
     * when the menu comes back so the menus keep their own refresh rate.
     *
     * A request, not a guarantee - the system can override it (e.g. a power-saving mode that is
     * already lower). A device with no 60Hz mode at this resolution is left alone. iOS needs
     * nothing: KorGE's GLKit controller already asks for 60 frames a second there.
     */
    private fun applyGameplayFrameRate(gameplay: Boolean) {
        val modeId = if (gameplay) sixtyHzModeId() else 0
        val attrs = window.attributes
        if (attrs.preferredDisplayModeId == modeId) return
        attrs.preferredDisplayModeId = modeId
        window.attributes = attrs
    }

    /** The display mode closest to 60Hz at the current resolution, or 0 (no preference) if none is within 1Hz. */
    private fun sixtyHzModeId(): Int {
        val display = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) display else {
            @Suppress("DEPRECATION") windowManager.defaultDisplay
        } ?: return 0
        val current = display.mode
        val best = display.supportedModes
            .filter { it.physicalWidth == current.physicalWidth && it.physicalHeight == current.physicalHeight }
            .minByOrNull { abs(it.refreshRate - GAMEPLAY_REFRESH_HZ) }
            ?: return 0
        return if (abs(best.refreshRate - GAMEPLAY_REFRESH_HZ) < 1f) best.modeId else 0
    }

    /**
     * Tells the shared layout model (game.model.DeviceScreen) how big this device's screen is, in
     * dp, so both halves of the app can size themselves to it: KorGE picks its virtual canvas
     * from it (below, and game.scene.DeviceViewport), and Compose reads the same object for safe
     * areas.
     *
     * `resources.displayMetrics` is the activity window's own size, which with the system bars
     * hidden (hideSystemBars) is the full display minus any display cutout the platform refuses
     * to lay out under. Publishing dp rather than pixels is what makes it comparable with iOS
     * points and with the design canvas, where 1 unit is 1 dp on the reference phone.
     */
    private fun publishScreenMetrics() {
        val dm = resources.displayMetrics
        val density = if (dm.density > 0f) dm.density else 1f
        DeviceScreen.publish(
            widthDp = (dm.widthPixels / density).toDouble(),
            heightDp = (dm.heightPixels / density).toDouble(),
        )
    }

    /**
     * Keeps the safe-area half of those metrics up to date. Cutout + mandatory gestures, and
     * deliberately not the full `systemGestures()` set: the mandatory strip is the part an app is
     * not allowed to consume (the home indicator, and the cutout itself), whereas the full
     * gesture insets reserve ~20dp down both long edges of a gesture-navigation phone, which
     * would push the D-pad and the jump cluster a visible distance inboard for no real gain -
     * the HUD already insets itself from the edges by more than that (GameplayScene's
     * `edgeInset`, which now takes the larger of its own value and this one).
     *
     * Insets arrive on the first layout pass, which is well before any level can be started, so
     * the first GameplayScene already sees them.
     */
    private fun observeSafeAreaInsets() {
        ViewCompat.setOnApplyWindowInsetsListener(window.decorView) { v, insets ->
            val dm = resources.displayMetrics
            val density = if (dm.density > 0f) dm.density else 1f
            val safe = insets.getInsets(
                WindowInsetsCompat.Type.displayCutout() or WindowInsetsCompat.Type.mandatorySystemGestures()
            )
            DeviceScreen.publishSafeArea(
                leftDp = (safe.left / density).toDouble(),
                topDp = (safe.top / density).toDouble(),
                rightDp = (safe.right / density).toDouble(),
                bottomDp = (safe.bottom / density).toDouble(),
            )
            // Hand the insets on to the view's own implementation rather than returning them
            // here: a listener on the decor view REPLACES its default onApplyWindowInsets, and
            // returning early from it would stop the dispatch that reaches the Compose tree.
            // This listener only reads.
            ViewCompat.onApplyWindowInsets(v, insets)
        }
    }

    // GameSfxOutput.kt's mixer thread/AudioTrack (see its own doc comment) runs forever once
    // started, with no lifecycle awareness of its own - without this it kept playing gameplay
    // audio (music + any in-flight one-shots) after leaving the app entirely, not just returning
    // to the in-app menu (which already stops music via stopBgMusic/stopMusic on its own).
    override fun onPause() {
        super.onPause()
        AndroidGameSfxOutputState.pauseEngine()
        // The KorGE view is deliberately never hidden here (see the class doc comment and
        // .junie/guidelines.md real-device bug #7), so its render loop - and GameplayScene's
        // updater with it - keeps running while a full-screen ad, the launcher, or another app is
        // in front of the player. Without this the level clock would bill them for that time.
        GameAppLifecycle.markBackground()
    }

    override fun onResume() {
        super.onResume()
        AndroidGameSfxOutputState.resumeEngine()
        GameAppLifecycle.markForeground()
        // A no-op once consent has settled; otherwise a retry for a launch that was offline, which
        // would leave ads off for the rest of the process. Never in a Test Lab run (see onCreate).
        if (!isTestLoop) AdConsent.gather(this)
    }

    override fun onDestroy() {
        super.onDestroy()
        InAppReview.clear()
    }
}
