package com.sample.demo.audio

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.media.MediaCodec
import android.media.MediaExtractor
import android.media.MediaFormat
import android.os.Build
import android.os.Process
import java.nio.ByteOrder
import java.util.concurrent.CopyOnWriteArrayList
import korlibs.audio.sound.AndroidNativeSoundProvider

// Same interface/logic as src/GameSfxOutput.kt + src@android/GameSfxOutput.android.kt, but
// without expect/actual: this module isn't a Kotlin Multiplatform project, so those two files
// can't be srcDir-included together (see android-shell/build.gradle.kts's sourceSets comment) -
// a single plain implementation is all this module needs. This is the one that actually ships -
// see GameSfxOutput's own doc comment in src/ for why it exists at all.
interface GameSfxOutput {
    fun prepare(clipFiles: List<String>)
    fun play(clipFile: String, volume: Float): Boolean
    fun isLoaded(clipFile: String): Boolean = false
    fun prepareMusic(clipFile: String): Boolean
    fun setMusicVolume(volume: Float)
    fun stopMusic()
}

/**
 * Just the pause/resume capability, kept separate from the concrete (file-private)
 * [AndroidGameSfxOutput] so [AndroidGameSfxOutputState] can hold a reference to it without a
 * visibility conflict - a public property can't expose a private-in-file type.
 */
interface PausableAudioEngine {
    fun pauseEngine()
    fun resumeEngine()
}

object AndroidGameSfxOutputState {
    @Volatile
    var context: Context? = null

    @Volatile
    var activeEngine: PausableAudioEngine? = null

    /**
     * Called from MainActivity's onPause/onResume - the mixer thread/AudioTrack described on
     * [AndroidGameSfxOutput] runs forever once started, with no lifecycle awareness of its own,
     * so without this it kept playing after leaving the app (backgrounding, not just an explicit
     * quit-to-menu, which already goes through stopBgMusic/stopMusic - this is the "the whole
     * engine" version of that for when the app itself is no longer in the foreground at all).
     */
    fun pauseEngine() {
        activeEngine?.pauseEngine()
    }

    fun resumeEngine() {
        activeEngine?.resumeEngine()
    }

    /**
     * Starts decoding the level music on a background thread, so the first level's load doesn't
     * (see MusicPcm). Call once [context] is set; safe to call again.
     */
    fun prewarmMusic(assetPath: String) {
        val c = context ?: return
        MusicPcm.prewarm(c, assetPath)
    }
}

/**
 * Real device testing worked through per-call `AudioTrack` (the original korlibs behavior),
 * `SoundPool`, a hand-rolled `MODE_STATIC` `AudioTrack` pool, and joining korlibs' own audio
 * session - each addressed a real, confirmed difference from korlibs' own bgmusic track, and
 * none of them closed the static. It also reproduced starting the phone's own screen recorder
 * (nothing to do with this app's code) yet never in any other game on the same device - narrowing
 * it to something structural about how this app opens audio, not a specific API misuse.
 *
 * This is the structural fix: **one** continuously-running `AudioTrack` (`MODE_STREAM`) for all
 * of gameplay's audio - music and every one-shot - fed by a single mixer thread that sums PCM
 * samples from a list of active "voices" before writing. This is how real engines do it (Unity,
 * Unreal, FMOD/Wwise all mix in software down to one hardware stream); the earlier attempts were
 * all still opening a separate `AudioTrack`/`SoundPool` stream per concept (music, then N SFX
 * slots), which is the opposite of that model and exactly the shape of setup a device's DSP chain
 * has to keep reconciling. With one stream, there is nothing left to reconcile.
 *
 * `bgmusic.mp3` is decoded once via `MediaExtractor`/`MediaCodec` (real 44.1kHz stereo PCM, not a
 * guess - see the `ffprobe` check that produced [prepareMusic]'s channel handling). SFX clips
 * reuse the existing WAV parsing, mono at the same 44.1kHz. The mixer upmixes mono into both
 * output channels; music and SFX share the same 44.1kHz stereo output format throughout, so no
 * resampling is needed anywhere in the mix loop.
 */
private class AndroidGameSfxOutput : GameSfxOutput, PausableAudioEngine {
    init {
        AndroidGameSfxOutputState.activeEngine = this
    }

    private class Clip(val pcm: ShortArray, val channels: Int)

    private class Voice(
        val pcm: ShortArray,
        val channels: Int,
        @Volatile var frame: Int,
        @Volatile var volume: Float,
        val looping: Boolean
    ) {
        val totalFrames: Int get() = pcm.size / channels
    }

    private val clips = mutableMapOf<String, Clip>()
    private val voices = CopyOnWriteArrayList<Voice>()
    private var musicVoice: Voice? = null
    private var sharedSessionId: Int? = null

    @Volatile private var track: AudioTrack? = null
    @Volatile private var running = false

    override fun prepare(clipFiles: List<String>) {
        val context = AndroidGameSfxOutputState.context ?: return
        resolveSharedSessionId(context)
        for (clipFile in clipFiles) {
            if (clips.containsKey(clipFile)) continue
            try {
                val bytes = context.assets.open(clipFile).use { it.readBytes() }
                val wav = parseWav(bytes) ?: continue
                if (wav.bitsPerSample != 16) continue
                clips[clipFile] = Clip(wav.toShortArray(), wav.channels)
            } catch (_: Throwable) {
                // Falls back to korlibs per playSfx's own contract - a stripped build or bad
                // asset path should cost the player nothing beyond losing this optimization.
            }
        }
        ensureEngineStarted()
    }

    override fun play(clipFile: String, volume: Float): Boolean {
        val clip = clips[clipFile] ?: return false
        if (track == null) return false
        voices.add(Voice(clip.pcm, clip.channels, 0, volume.coerceIn(0f, 1f), looping = false))
        return true
    }

    override fun isLoaded(clipFile: String): Boolean = track != null && clips.containsKey(clipFile)

    override fun prepareMusic(clipFile: String): Boolean {
        if (musicVoice != null) return true
        val context = AndroidGameSfxOutputState.context ?: return false
        resolveSharedSessionId(context)
        return try {
            // Decoded once per process (MusicPcm), so a later stopMusic() + prepareMusic()
            // (RESTART, RETRY, a fresh level) replays from the same PCM. Usually already decoded
            // in the background while the menu was up (AndroidGameSfxOutputState.prewarmMusic);
            // if that is still running this waits for it rather than decoding twice.
            val pcm = MusicPcm.get(context, clipFile) ?: return false
            ensureEngineStarted()
            if (track == null) return false
            val voice = Voice(pcm.data, pcm.channels, 0, 0f, looping = true)
            musicVoice = voice
            voices.add(voice)
            true
        } catch (_: Throwable) {
            false
        }
    }

    override fun setMusicVolume(volume: Float) {
        musicVoice?.volume = volume.coerceIn(0f, 1f)
    }

    override fun stopMusic() {
        musicVoice?.let { voices.remove(it) }
        musicVoice = null
    }

    /**
     * Called via [AndroidGameSfxOutputState.pauseEngine]/`resumeEngine` from MainActivity's
     * onPause/onResume. `AudioTrack.pause()` on a `MODE_STREAM` track is enough on its own - the
     * mixer thread's blocking `write()` call (see [mixerLoop]) simply stops draining and blocks
     * once the track's internal buffer fills, with no separate thread-suspend logic needed; a
     * later `play()` resumes draining and the loop picks up right where it left off.
     */
    override fun pauseEngine() {
        try { track?.pause() } catch (_: Throwable) {}
    }

    override fun resumeEngine() {
        try { track?.play() } catch (_: Throwable) {}
    }

    private fun resolveSharedSessionId(context: Context) {
        if (sharedSessionId != null) return
        try {
            AndroidNativeSoundProvider.ensureAudioManager(context)
            val id = AndroidNativeSoundProvider.audioSessionId
            sharedSessionId = if (
                id != AndroidNativeSoundProvider.UNSET_AUDIO_SESSION_ID &&
                id != AndroidNativeSoundProvider.INVALID_AUDIO_SESSION_ID
            ) id else null
        } catch (_: Throwable) {
            sharedSessionId = null
        }
    }

    @Synchronized
    private fun ensureEngineStarted() {
        if (track != null) return
        try {
            val minBufBytes = AudioTrack.getMinBufferSize(
                SAMPLE_RATE, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_16BIT
            )
            val bufferSizeBytes = maxOf(minBufBytes, CHUNK_SAMPLES * 2 * 6)
            val format = AudioFormat.Builder()
                .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                .setSampleRate(SAMPLE_RATE)
                .setChannelMask(AudioFormat.CHANNEL_OUT_STEREO)
                .build()
            val builder = AudioTrack.Builder()
                .setAudioAttributes(
                    AudioAttributes.Builder()
                        // Matches korlibs' own (would-be) bgmusic track - see this class's doc
                        // comment history for why that mattered even before this rewrite.
                        .setUsage(AudioAttributes.USAGE_GAME)
                        .setContentType(AudioAttributes.CONTENT_TYPE_UNKNOWN)
                        .build()
                )
                .setAudioFormat(format)
                .setBufferSizeInBytes(bufferSizeBytes)
                .setTransferMode(AudioTrack.MODE_STREAM)
            sharedSessionId?.let { builder.setSessionId(it) }
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                builder.setPerformanceMode(AudioTrack.PERFORMANCE_MODE_NONE)
            }
            val t = builder.build()
            t.play()
            track = t
            running = true
            Thread({ mixerLoop() }, "GameAudioMixer").apply {
                isDaemon = true
                start()
            }
        } catch (_: Throwable) {
            track = null
        }
    }

    /**
     * One thread, one stream, for the app's whole life - never stopped, matching this project's
     * existing "prime/build once per process" precedent for gameplay audio. Reads [voices] each
     * chunk, sums every active voice's samples (mono upmixed to both channels), clamps once, and
     * blocking-writes the result - `AudioTrack.write(..., WRITE_BLOCKING)` itself paces this loop
     * to real time, so there is no separate timing/sleep logic needed here.
     */
    private fun mixerLoop() {
        Process.setThreadPriority(Process.THREAD_PRIORITY_URGENT_AUDIO)
        val mixBuffer = IntArray(CHUNK_SAMPLES)
        val outBuffer = ShortArray(CHUNK_SAMPLES)
        val t = track ?: return
        while (running) {
            java.util.Arrays.fill(mixBuffer, 0)
            for (voice in voices) {
                val ch = voice.channels
                var frame = voice.frame
                val totalFrames = voice.totalFrames
                if (totalFrames <= 0) continue
                var i = 0
                while (i < CHUNK_FRAMES) {
                    if (frame >= totalFrames) {
                        if (voice.looping) frame = 0 else break
                    }
                    val base = frame * ch
                    val vol = voice.volume
                    if (ch == 1) {
                        val s = (voice.pcm[base] * vol).toInt()
                        mixBuffer[i * 2] += s
                        mixBuffer[i * 2 + 1] += s
                    } else {
                        mixBuffer[i * 2] += (voice.pcm[base] * vol).toInt()
                        mixBuffer[i * 2 + 1] += (voice.pcm[base + 1] * vol).toInt()
                    }
                    frame++
                    i++
                }
                voice.frame = frame
                if (!voice.looping && frame >= totalFrames) {
                    voices.remove(voice)
                }
            }
            for (i in 0 until CHUNK_SAMPLES) {
                outBuffer[i] = mixBuffer[i].coerceIn(-32768, 32767).toShort()
            }
            try {
                t.write(outBuffer, 0, CHUNK_SAMPLES, AudioTrack.WRITE_BLOCKING)
            } catch (_: Throwable) {
                running = false
            }
        }
    }

    private class WavPcm(val sampleRate: Int, val channels: Int, val bitsPerSample: Int, val data: ByteArray) {
        fun toShortArray(): ShortArray {
            val n = data.size / 2
            val out = ShortArray(n)
            for (i in 0 until n) {
                val lo = data[i * 2].toInt() and 0xFF
                val hi = data[i * 2 + 1].toInt()
                out[i] = ((hi shl 8) or lo).toShort()
            }
            return out
        }
    }

    /** Minimal canonical-WAV chunk walk - RIFF/WAVE, "fmt " for format, "data" for PCM bytes. */
    private fun parseWav(bytes: ByteArray): WavPcm? {
        if (bytes.size < 44) return null
        if (String(bytes, 0, 4, Charsets.US_ASCII) != "RIFF") return null
        if (String(bytes, 8, 4, Charsets.US_ASCII) != "WAVE") return null
        fun le32(o: Int) = (bytes[o].toInt() and 0xFF) or ((bytes[o + 1].toInt() and 0xFF) shl 8) or
            ((bytes[o + 2].toInt() and 0xFF) shl 16) or ((bytes[o + 3].toInt() and 0xFF) shl 24)
        fun le16(o: Int) = (bytes[o].toInt() and 0xFF) or ((bytes[o + 1].toInt() and 0xFF) shl 8)

        var pos = 12
        var sampleRate = 44100
        var channels = 1
        var bitsPerSample = 16
        var dataOffset = -1
        var dataSize = -1
        while (pos + 8 <= bytes.size) {
            val id = String(bytes, pos, 4, Charsets.US_ASCII)
            val size = le32(pos + 4)
            val body = pos + 8
            if (body + size > bytes.size) break
            when (id) {
                "fmt " -> {
                    channels = le16(body + 2)
                    sampleRate = le32(body + 4)
                    bitsPerSample = le16(body + 14)
                }
                "data" -> {
                    dataOffset = body
                    dataSize = size
                }
            }
            pos = body + size + (size and 1) // chunks are word-aligned
        }
        if (dataOffset < 0 || dataSize < 0 || dataOffset + dataSize > bytes.size) return null
        return WavPcm(sampleRate, channels, bitsPerSample, bytes.copyOfRange(dataOffset, dataOffset + dataSize))
    }

    private companion object {
        const val SAMPLE_RATE = 44100
        const val CHUNK_FRAMES = 882 // 20ms @ 44.1kHz
        const val CHUNK_SAMPLES = CHUNK_FRAMES * 2 // stereo interleaved
    }
}

private class DecodedPcm(val data: ShortArray, val channels: Int)

/**
 * bgmusic.mp3's decoded PCM, once per process. Decoding used to run inside the first level's
 * load on KorGE's GL thread: 10.4s on a Galaxy A52 (Samsung's hardware MP3 decoder, Test Lab
 * 2026-11-24), the whole time a frozen screen - and a Redmi Note 13 ANR'd when Android had to wait
 * for that thread while the app was being hidden mid-load. [prewarm] now decodes it on a
 * background thread while the menu is up; [get] waits for that decode if it is still running and
 * only decodes itself if none was started (or it failed). After the first launch it is read from
 * the cache folder instead of decoded (see [loadOrDecode]). Costs ~13MB of memory from the menu
 * on, and ~13MB in the cache folder.
 */
private object MusicPcm {
    private val lock = Object()
    private var pcm: DecodedPcm? = null
    private var decoding = false

    fun prewarm(context: Context, assetPath: String) {
        synchronized(lock) {
            if (pcm != null || decoding) return
            decoding = true
        }
        // Normal priority, not THREAD_PRIORITY_BACKGROUND: in the background group it took 15s on
        // the emulator (competing with the intro video and GamePreload), long enough that the first
        // level sat waiting for it in [get].
        Thread({
            val result = loadOrDecode(context, assetPath)
            synchronized(lock) {
                pcm = result
                decoding = false
                lock.notifyAll()
            }
        }, "MusicDecode").apply {
            isDaemon = true
            start()
        }
    }

    fun get(context: Context, assetPath: String): DecodedPcm? {
        synchronized(lock) {
            if (decoding) {
                val waitStart = android.os.SystemClock.elapsedRealtime()
                while (decoding) lock.wait()
                android.util.Log.i("GameSfxOutput", "level waited ${android.os.SystemClock.elapsedRealtime() - waitStart}ms for the music decode")
            }
            pcm?.let { return it }
        }
        // No background decode ran, or it failed: decode here, the old way.
        val result = loadOrDecode(context, assetPath)
        synchronized(lock) { if (pcm == null) pcm = result }
        return result
    }

    /**
     * The decoded PCM from the app's cache folder when an earlier launch saved it, else a fresh
     * [decode] that is then saved there. Decoding costs ~10s on slow phones however the loop is
     * written - each of the track's ~2,800 MP3 frames is a round trip to Android's media service
     * (measured on the emulator: 10.4s, of which only 0.9s was copying) - so it should happen
     * once per install, not once per launch. Reading the ~13MB file back takes well under a
     * second. The name carries the asset's size, so a changed bgmusic.mp3 is decoded again;
     * Android may clear the cache folder at any time, which only means one more decode.
     */
    private fun loadOrDecode(context: Context, assetPath: String): DecodedPcm? {
        val assetLength = try {
            context.assets.openFd(assetPath).use { it.length }
        } catch (_: Throwable) {
            return decode(context, assetPath)
        }
        val file = java.io.File(context.cacheDir, "decoded_${assetPath.substringAfterLast('/')}_$assetLength.pcm")
        readCache(file)?.let { return it }
        val pcm = decode(context, assetPath) ?: return null
        writeCache(file, pcm)
        return pcm
    }

    // Layout: magic, channels, sample count (ints), then the samples, all little-endian.
    private const val CACHE_MAGIC = 0x50434d31 // "PCM1"

    private fun readCache(file: java.io.File): DecodedPcm? {
        if (!file.isFile) return null
        return try {
            val started = android.os.SystemClock.elapsedRealtime()
            java.io.RandomAccessFile(file, "r").use { raf ->
                val buf = raf.channel.map(java.nio.channels.FileChannel.MapMode.READ_ONLY, 0, raf.length())
                    .order(ByteOrder.LITTLE_ENDIAN)
                if (buf.remaining() < 12 || buf.int != CACHE_MAGIC) return null
                val channels = buf.int
                val count = buf.int
                if (channels !in 1..2 || count < 0 || buf.remaining().toLong() != count * 2L) return null
                val data = ShortArray(count)
                buf.asShortBuffer().get(data)
                android.util.Log.i("GameSfxOutput", "read ${file.name} in ${android.os.SystemClock.elapsedRealtime() - started}ms")
                DecodedPcm(data, channels)
            }
        } catch (_: Throwable) {
            null
        }
    }

    private fun writeCache(file: java.io.File, pcm: DecodedPcm) {
        val tmp = java.io.File(file.parentFile, file.name + ".tmp")
        try {
            // Older files (a previous bgmusic.mp3) are left for nothing - clear them first.
            file.parentFile?.listFiles { f -> f.name.startsWith("decoded_") && f.name != file.name }?.forEach { it.delete() }
            java.io.FileOutputStream(tmp).channel.use { ch ->
                val header = java.nio.ByteBuffer.allocate(12).order(ByteOrder.LITTLE_ENDIAN)
                header.putInt(CACHE_MAGIC).putInt(pcm.channels).putInt(pcm.data.size).flip()
                while (header.hasRemaining()) ch.write(header)
                val chunk = java.nio.ByteBuffer.allocate(64 * 1024).order(ByteOrder.LITTLE_ENDIAN)
                val shorts = chunk.asShortBuffer()
                var offset = 0
                while (offset < pcm.data.size) {
                    val n = minOf(shorts.capacity(), pcm.data.size - offset)
                    shorts.clear()
                    shorts.put(pcm.data, offset, n)
                    chunk.position(0).limit(n * 2)
                    while (chunk.hasRemaining()) ch.write(chunk)
                    offset += n
                }
            }
            if (!tmp.renameTo(file)) tmp.delete()
        } catch (_: Throwable) {
            tmp.delete()
        }
    }

    /**
     * Standard `MediaExtractor`/`MediaCodec` decode-to-PCM - the whole ~73s track is short enough
     * to hold fully decoded, so the mixer thread never has to decode on the fly. Feeds every free
     * input buffer and drains every ready output each pass, and only waits (1ms) when a pass made
     * no progress: the old loop queued one input then waited up to 10ms for one output, every
     * frame, stalling whenever the decoder wanted input instead.
     */
    private fun decode(context: Context, assetPath: String): DecodedPcm? {
        val started = android.os.SystemClock.elapsedRealtime()
        val extractor = MediaExtractor()
        var codec: MediaCodec? = null
        return try {
            context.assets.openFd(assetPath).use { afd ->
                extractor.setDataSource(afd.fileDescriptor, afd.startOffset, afd.length)
            }
            var trackIndex = -1
            var format: MediaFormat? = null
            for (i in 0 until extractor.trackCount) {
                val f = extractor.getTrackFormat(i)
                val mime = f.getString(MediaFormat.KEY_MIME) ?: continue
                if (mime.startsWith("audio/")) {
                    trackIndex = i
                    format = f
                    break
                }
            }
            if (trackIndex < 0 || format == null) return null
            extractor.selectTrack(trackIndex)
            val mime = format.getString(MediaFormat.KEY_MIME) ?: return null
            val c = MediaCodec.createDecoderByType(mime)
            codec = c
            c.configure(format, null, null, 0)
            c.start()

            var outChannels = format.getInteger(MediaFormat.KEY_CHANNEL_COUNT)
            val chunks = ArrayList<ShortArray>()
            var totalShorts = 0
            val bufferInfo = MediaCodec.BufferInfo()
            var sawInputEOS = false
            var sawOutputEOS = false
            var progressed = true

            while (!sawOutputEOS) {
                while (!sawInputEOS) {
                    val inIndex = c.dequeueInputBuffer(0)
                    if (inIndex < 0) break
                    val inBuffer = c.getInputBuffer(inIndex)!!
                    val sampleSize = extractor.readSampleData(inBuffer, 0)
                    if (sampleSize < 0) {
                        c.queueInputBuffer(inIndex, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM)
                        sawInputEOS = true
                    } else {
                        c.queueInputBuffer(inIndex, 0, sampleSize, extractor.sampleTime, 0)
                        extractor.advance()
                    }
                    progressed = true
                }
                // Wait only after a pass that moved nothing, and then briefly: a stalled pass is
                // usually the decoder waiting for input we can't see yet, so a long wait here costs
                // the whole wait every time (2,800 frames x 10ms was the old loop's ~10s).
                var timeoutUs = if (progressed) 0L else if (sawInputEOS) 10_000L else 1_000L
                progressed = false
                drain@ while (true) {
                    val outIndex = c.dequeueOutputBuffer(bufferInfo, timeoutUs)
                    timeoutUs = 0L
                    when {
                        outIndex >= 0 -> {
                            val outBuffer = c.getOutputBuffer(outIndex)
                            if (outBuffer != null && bufferInfo.size > 0) {
                                outBuffer.order(ByteOrder.LITTLE_ENDIAN)
                                outBuffer.position(bufferInfo.offset)
                                outBuffer.limit(bufferInfo.offset + bufferInfo.size)
                                val shortBuf = outBuffer.asShortBuffer()
                                val chunk = ShortArray(shortBuf.remaining())
                                shortBuf.get(chunk)
                                chunks.add(chunk)
                                totalShorts += chunk.size
                            }
                            c.releaseOutputBuffer(outIndex, false)
                            progressed = true
                            if (bufferInfo.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM != 0) {
                                sawOutputEOS = true
                                break@drain
                            }
                        }
                        outIndex == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED -> {
                            outChannels = c.outputFormat.getInteger(MediaFormat.KEY_CHANNEL_COUNT)
                            progressed = true
                        }
                        // INFO_TRY_AGAIN_LATER: nothing ready yet. (INFO_OUTPUT_BUFFERS_CHANGED
                        // needs nothing with getOutputBuffer(index); the next pass picks up.)
                        else -> break@drain
                    }
                }
            }
            val result = ShortArray(totalShorts)
            var offset = 0
            for (chunk in chunks) {
                chunk.copyInto(result, offset)
                offset += chunk.size
            }
            android.util.Log.i("GameSfxOutput", "decoded $assetPath in ${android.os.SystemClock.elapsedRealtime() - started}ms")
            DecodedPcm(result, outChannels)
        } catch (_: Throwable) {
            null
        } finally {
            try { codec?.stop() } catch (_: Throwable) {}
            try { codec?.release() } catch (_: Throwable) {}
            try { extractor.release() } catch (_: Throwable) {}
        }
    }
}

fun getGameSfxOutput(): GameSfxOutput? = AndroidGameSfxOutput()
