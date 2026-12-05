package com.infiltrate.androidshell

import android.util.Log
import game.model.GameAnalytics

/**
 * Keeps one specific korlibs audio failure from closing the app - 1.1.7's top crash (13 users,
 * older phones, Android 7-8.1): "stop() called on uninitialized AudioTrack". When a phone refuses
 * a new `AudioTrack` (too many open at once, or low memory), korlibs gets a broken one back, and
 * its own cleanup then calls `stop()` on it on korlibs' audio thread, where no code of ours can
 * catch it. GameAudio.primeAll no longer opens the burst of tracks that set it off; this catches
 * what is left (the ambience beds and the music fallback still use korlibs on Android).
 *
 * Matched narrowly, so every other crash still reaches Play as before: an IllegalStateException
 * thrown from inside `android.media.AudioTrack` with Android's "uninitialized AudioTrack" message.
 * That matches on framework names only, which R8 never renames (korlibs' own classes are renamed
 * in release builds, so they can't be matched). None of our own code can throw it uncaught: the
 * native mixer (GameSfxOutput) never calls `stop()` and wraps `play()`/`pause()` in try/catch.
 *
 * kotlinx.coroutines hands an uncaught coroutine exception to this handler directly rather than
 * letting it end the thread, so korlibs' audio dispatcher keeps running; the only effect is that
 * the one sound that failed stays silent. Counted in Analytics (`audio_track_failed`) since Play
 * no longer sees it.
 */
object AudioTrackCrashGuard {
    fun install() {
        val previous = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { thread, error ->
            if (isUninitializedAudioTrack(error)) {
                Log.w("AudioTrackCrashGuard", "ignored on ${thread.name}: ${error.message}")
                try {
                    GameAnalytics.sink?.logEvent("audio_track_failed", emptyMap())
                } catch (_: Throwable) {
                }
            } else {
                previous?.uncaughtException(thread, error)
            }
        }
    }

    internal fun isUninitializedAudioTrack(error: Throwable): Boolean =
        error is IllegalStateException &&
            error.message?.contains("uninitialized AudioTrack") == true &&
            error.stackTrace.firstOrNull()?.className == "android.media.AudioTrack"
}
