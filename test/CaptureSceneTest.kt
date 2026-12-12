package test

import game.model.*
import kotlin.math.abs
import kotlin.test.*

/** The end of level 9: the yard goes dead and guards take the figure on the floor (CaptureScene). */
class CaptureSceneTest {

    private val dt = 1.0 / 60.0
    private val table = LevelData.LEVEL_9_LAYOUT.tables.single()
    private fun recording() = RunRecording.decode(java.io.File("resources/level8_run.txt").readText())!!

    /** Level 9, [seconds] in, and the player then stepped along the table into the exit. */
    private fun finishedAfter(seconds: Double, level: LevelData = LevelData.DEFAULT_LEVEL_9): GameWorld {
        val world = GameWorld.createDefault(level).also { it.attachEcho(recording()) }
        world.spawnGraceTimer = 1e9 // nothing sees him: this is about what comes after the exit
        world.laserGraceTimer = 1e9
        var t = 0.0
        while (t < seconds) { world.update(dt, 0.0, false); t += dt }
        assertFalse(world.isGameOver)
        world.player.resetTo(world.exitZone.x - world.player.width - 20.0, table.top - world.player.height)
        var frames = 0
        while (!world.isLevelComplete && frames++ < 240) world.update(dt, 1.0, false)
        assertTrue(world.isLevelComplete, "walked along the table into the exit")
        assertFalse(world.touchedGround)
        return world
    }

    /** Plays the ending out, [each] frame; returns how long it took. */
    private fun play(world: GameWorld, each: (CaptureScene) -> Unit = {}): Double {
        var t = 0.0
        while (world.isCaptureScenePlaying) {
            world.update(dt, 1.0, true)
            each(world.captureScene!!)
            t += dt
            assertTrue(t < 30.0, "the ending ends")
        }
        return t
    }

    private fun assertTaken(world: GameWorld) {
        val scene = world.captureScene!!
        val echo = world.echo!!
        val ground = world.platforms.first { it.y > 300.0 }.y
        assertTrue(scene.isCaught && echo.current.isCrouching, "he goes down")
        assertEquals(scene.markX, echo.x, 1e-9, "where his run ended")
        assertEquals(ground, echo.bounds.bottom, 1e-9, "on the floor")
        assertTrue(scene.guards.any { it.center.x < echo.centerX } && scene.guards.any { it.center.x > echo.centerX }, "a guard on each side")
        for (g in scene.guards) {
            assertFalse(g.isWalking)
            assertEquals(ground, g.y + g.height, 1e-9, "guards on the floor, under the table")
            assertTrue((echo.centerX - g.center.x) * g.facing > 0.0, "every torch on him")
        }
        assertEquals(CaptureScene.GUARD_REACH, scene.guards.minOf { abs(it.center.x - echo.centerX) }, 1e-6)
    }

    @Test
    fun testTheYardGoesDeadTheMomentLevel9IsComplete() {
        val world = finishedAfter(60.0)
        assertTrue(world.isCaptureScenePlaying)
        val bots = world.cameraBots.map { it.x }
        assertTrue(world.cameraBots.all { it.isDeactivated }, "every bot off")
        play(world) {
            assertTrue(world.lasers.none { it.isActive }, "no beam lit")
            assertEquals(bots, world.cameraBots.map { it.x }, "no bot moves")
        }
    }

    @Test
    fun testGuardsTakeTheFigureWaitingAtTheEndOfHisRun() {
        val world = finishedAfter(recording().duration + 1.0)
        assertEquals(EchoState.FINISHED, world.echo!!.state)
        val view = world.exitZone.x - 360.0..world.worldWidth
        val scene = world.captureScene!!
        assertTrue(scene.guards.all { it.bounds.right < view.start || it.x > view.endInclusive }, "they start out of sight")
        var sawHimStandingFirst = false
        val seconds = play(world) { if (!it.areGuardsIn && !world.echo!!.current.isCrouching) sawHimStandingFirst = true }
        assertTrue(sawHimStandingFirst)
        assertTaken(world)
        assertTrue(seconds in 4.0..9.0, "a short ending ($seconds s)")
    }

    @Test
    fun testTheGuardsDoNotMarchInStep() {
        // "dont make the two guards have exact walk cycles. thats very weird". On every width of view
        // a phone or tablet gives, the pair coming in together is never at the same point of the
        // stride - nor half a cycle off, the same silhouette on the other foot - and they do not
        // stop together.
        for (viewWidth in listOf(593.0, 640.0, 720.0, 770.0, 800.0, 860.0, 960.0, 1067.0)) {
            val echo = EchoRunner(recording())
            while (echo.state == EchoState.PLAYING) echo.update(dt) {}
            val world = GameWorld.createDefault(LevelData.DEFAULT_LEVEL_9)
            val scene = CaptureScene(echo, 440.0, world.worldWidth - viewWidth, world.worldWidth)
            val (lead, rear) = scene.guards
            var closest = 1.0
            // By place in the list: a Guard is a data class, its hash changes as he walks.
            val stopped = arrayOfNulls<Double>(scene.guards.size)
            var t = 0.0
            while (scene.isPlaying && t < 30.0) {
                scene.update(dt)
                t += dt
                if (!scene.areGuardsIn) continue
                if (lead.isWalking && rear.isWalking) {
                    val apart = abs(lead.walkPhase - rear.walkPhase) % 0.5
                    closest = minOf(closest, apart, 0.5 - apart)
                }
                scene.guards.forEachIndexed { i, g ->
                    if (stopped[i] == null && !g.isWalking && t > CaptureScene.POWER_CUT_SECONDS + 0.5) stopped[i] = t
                }
            }
            val stops = stopped.map { it!! }
            println("[Capture] view $viewWidth: strides at least ${"%.2f".format(closest)} of a cycle apart, stops at ${stops.map { "%.2f".format(it) }}")
            assertTrue(closest >= 0.12, "view $viewWidth: $closest of a cycle apart")
            assertTrue(abs(stops[0] - stops[1]) >= 0.3, "view $viewWidth: they stop at $stops")
        }
    }

    @Test
    fun testAFigureStillOnHisWayWalksInFirst() {
        // Quicker than the recording: he is somewhere back in the yard, out of sight.
        val world = finishedAfter(20.0)
        assertEquals(CaptureScene.Phase.POWER_CUT, world.captureScene!!.phase)
        var lastX = Double.NaN
        val seconds = play(world) {
            val x = world.echo!!.x
            if (!lastX.isNaN()) assertTrue(x >= lastX - 1e-9 && x - lastX < 10.0, "walks on, never jumps ($lastX -> $x)")
            lastX = x
        }
        assertTaken(world)
        assertTrue(seconds < 12.0, "$seconds s")
    }

    @Test
    fun testTheEndingChangesNothingAboutTheResult() {
        var completed = 0
        val world = finishedAfter(30.0)
        world.onLevelComplete = { completed++ }
        world.onGameOver = { fail("nothing can be lost any more") }
        val before = world.getLevelResult()
        play(world)
        assertEquals(before, world.getLevelResult(), "time, stars and objectives as they were in the exit")
        assertEquals(0, completed, "completed once, before the ending")
        assertEquals(table.top, world.player.y + world.player.height, 1.0, "the player still on the table, above it all")
        assertFalse(world.isGameOver)
    }

    @Test
    fun testPausingHoldsItAndARestartForgetsIt() {
        val world = finishedAfter(30.0)
        repeat(100) { world.update(dt, 0.0, false) }
        val phase = world.captureScene!!.phase
        val x = world.echo!!.x
        world.isSuspended = true
        repeat(600) { world.update(dt, 0.0, false) }
        assertEquals(phase, world.captureScene!!.phase)
        assertEquals(x, world.echo!!.x)
        world.restartLevel()
        assertNull(world.captureScene)
        assertEquals(EchoState.PLAYING, world.echo!!.state)
        assertTrue(world.cameraBots.none { it.isDeactivated } && world.lasers.none { it.isDisabled })
    }

    @Test
    fun testOnlyLevel9EndsThisWay() {
        assertEquals(listOf("level_9"), LevelData.DEFAULT_LEVELS.filter { it.endsWithCapture }.map { it.id })
        // Without a recording to take (its file failed to load) the level just ends.
        val world = GameWorld.createDefault(LevelData.DEFAULT_LEVEL_9)
        world.player.resetTo(world.exitZone.x, table.top - world.player.height)
        repeat(5) { world.update(dt, 0.0, false) }
        assertTrue(world.isLevelComplete)
        assertFalse(world.isCaptureScenePlaying)
    }
}
